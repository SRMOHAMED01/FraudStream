package com.fraudstream;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fraudstream.model.Canonical;
import com.fraudstream.model.Features;
import com.fraudstream.rules.RuleSet;
import java.io.IOException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

final class EventCodec {
    private static final ObjectMapper JSON = new ObjectMapper()
        .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final Set<String> CHANNELS = Set.of("WEB", "POS", "MOBILE", "ATM");
    private static final List<String> IDS = List.of("account_id", "merchant_id", "device_id");

    static ObjectNode validate(byte[] bytes) throws IOException {
        JsonNode input = bytes == null ? null : JSON.readTree(bytes);
        require(input != null && input.isObject() && input.size() == 11);
        for (String field : IDS) {
            String id = field(input, field);
            require(!id.isEmpty() && id.codePointCount(0, id.length()) <= 100);
        }
        require(field(input, "transaction_id")
            .matches("(?i)[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}"));
        Instant.parse(field(input, "event_time")).toEpochMilli();
        Instant.parse(field(input, "produced_at")).toEpochMilli();
        require(field(input, "currency").equals("MAD"));
        require(field(input, "country").matches("[A-Z]{2}"));
        require(CHANNELS.contains(field(input, "channel")));
        JsonNode version = input.path("schema_version");
        require(version.isIntegralNumber() && version.canConvertToInt() && version.intValue() == 1);
        JsonNode amount = input.path("amount_minor");
        require(amount.isIntegralNumber() && amount.canConvertToLong()
            && amount.longValue() >= 1 && amount.longValue() <= 1_000_000_000_000L);
        return (ObjectNode) input;
    }

    private static String field(JsonNode input, String name) {
        JsonNode value = input.path(name);
        require(value.isTextual());
        return value.textValue();
    }

    private static void require(boolean valid) {
        if (!valid) {
            throw new IllegalArgumentException("Invalid transaction fields");
        }
    }

    static String encode(Object input) {
        try {
            return JSON.writeValueAsString(input);
        } catch (JsonProcessingException failure) {
            throw new IllegalStateException("Cannot serialize event", failure);
        }
    }

    static JsonNode decode(String input) {
        try {
            return JSON.readTree(input);
        } catch (JsonProcessingException failure) {
            throw new IllegalStateException("Cannot read validated event", failure);
        }
    }

    static long eventTime(JsonNode input) {
        return Instant.parse(input.path("event_time").asText()).toEpochMilli();
    }

    static Map<String, Object> source(String topic, int partition, long offset) {
        return Map.of("topic", topic, "partition", partition, "offset", offset);
    }

    static String envelope(ObjectNode input, Map<String, Object> source) {
        return encode(Map.of("transaction", input, "source", source));
    }

    static String rejection(Object source, String kind, String reason, Long watermark) {
        Map<String, Object> event = new HashMap<>();
        event.put("source", source);
        event.put("kind", kind);
        event.put("reason_code", reason);
        event.put("observed_at", Instant.now().toString());
        if (watermark != null) {
            event.put("watermark", Instant.ofEpochMilli(watermark).toString());
        }
        return encode(event);
    }

    static String inputHash(JsonNode input) {
        Map<String, Object> fields = new HashMap<>();
        input.fields().forEachRemaining(field -> {
            if (!field.getKey().equals("produced_at")) {
                JsonNode value = field.getValue();
                fields.put(field.getKey(), value.isTextual() ? value.textValue() : value.longValue());
            }
        });
        return Canonical.sha256(fields);
    }

    static Features features(JsonNode current, List<JsonNode> prior, long windowMs) {
        long eventTime = eventTime(current);
        int count = 0;
        long sum = 0;
        boolean seenDevice = false;
        JsonNode latest = null;
        long latestTime = Long.MIN_VALUE;
        for (JsonNode previous : prior) {
            long timestamp = eventTime(previous);
            if (timestamp < eventTime - windowMs || timestamp >= eventTime) {
                continue;
            }
            count++;
            sum += previous.path("amount_minor").asLong();
            seenDevice |= previous.path("device_id").equals(current.path("device_id"));
            if (timestamp >= latestTime) {
                latest = previous;
                latestTime = timestamp;
            }
        }
        boolean countryChange = latest != null && !latest.path("country").equals(current.path("country"));
        return new Features(count, sum, count > 0 && !seenDevice, countryChange, current.path("amount_minor").asLong());
    }

    static String decision(JsonNode envelope, Features features, String inputHash, RuleSet rules) {
        JsonNode input = envelope.path("transaction");
        List<String> signals = new ArrayList<>();
        if (features.amountMinor() >= 50_000) signals.add("DEMO_HIGH_AMOUNT");
        if (features.countPrior5m() >= 3) signals.add("DEMO_VELOCITY");
        if (features.countryChange()) signals.add("DEMO_COUNTRY_CHANGE");
        if (features.newDevice()) signals.add("DEMO_NEW_DEVICE");
        RuleSet.Evaluation evaluation = rules.evaluate(signals);
        String transactionId = input.path("transaction_id").asText().toLowerCase(java.util.Locale.ROOT);
        Map<String, Object> decision = new HashMap<>();
        decision.put("decision_id", transactionId + ":" + rules.version() + ":online-v1");
        decision.put("transaction_id", transactionId);
        decision.put("account_id", input.path("account_id").asText());
        decision.put("rules_version", rules.version());
        decision.put("pipeline_version", "online-v1");
        decision.put("event_time", input.path("event_time").asText());
        decision.put("risk_score", evaluation.riskScore());
        decision.put("action", evaluation.action());
        decision.put("reasons", evaluation.reasons());
        decision.put("features", Map.of(
            "count_prior_5m", features.countPrior5m(),
            "sum_prior_5m_minor", features.sumPrior5m(),
            "new_device", features.newDevice(),
            "country_change", features.countryChange(),
            "amount_minor", features.amountMinor()
        ));
        decision.put("channel", input.path("channel").asText());
        decision.put("late", false);
        decision.put("canonical_input_hash", inputHash);
        decision.put("canonical_decision_hash", Canonical.sha256(decision));
        decision.put("produced_at", input.path("produced_at").asText());
        decision.put("scored_at", Instant.now().toString());
        decision.put("source", envelope.path("source"));
        return encode(decision);
    }
}
