package com.fraudstream;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fraudstream.model.Features;
import com.fraudstream.rules.RuleSet;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class EventCodecTest {
    private ObjectNode sample() throws IOException {
        return EventCodec.validate(Files.readAllBytes(Path.of("../contracts/examples/transaction.json")));
    }

    @Test
    void rejectsEmptyMalformedAndExtraFields() throws Exception {
        assertThrows(IOException.class, () -> EventCodec.validate("{".getBytes(StandardCharsets.UTF_8)));
        assertThrows(IllegalArgumentException.class, () -> EventCodec.validate(new byte[0]));
        ObjectNode input = sample().put("extra", true);
        assertThrows(IllegalArgumentException.class,
            () -> EventCodec.validate(EventCodec.encode(input).getBytes(StandardCharsets.UTF_8)));
    }

    @Test
    void usesOnlyPreviousEventsInsideTheWindow() throws Exception {
        ObjectNode current = sample();
        ObjectNode prior = current.deepCopy().put("event_time", "2026-12-23T09:25:00Z")
            .put("device_id", "previous").put("country", "FR");
        ObjectNode future = current.deepCopy().put("event_time", "2026-12-23T09:30:01Z");
        ObjectNode expired = current.deepCopy().put("event_time", "2026-12-23T09:24:59Z");
        Features features = EventCodec.features(current, List.of(prior, future, expired), 300_000);
        assertEquals(1, features.countPrior5m());
        assertEquals(prior.path("amount_minor").asLong(), features.sumPrior5m());
        assertTrue(features.newDevice());
        assertTrue(features.countryChange());
    }

    @Test
    void scoreAndDecisionHashDoNotDependOnTransportMetadata() throws Exception {
        ObjectNode current = sample();
        ObjectNode replay = current.deepCopy().put("produced_at", "2026-12-23T09:31:01Z");
        String hash = EventCodec.inputHash(current);
        assertEquals(hash, EventCodec.inputHash(replay));
        assertEquals("32bfa0723dca212629a94aa3d67bc9529c9bd088ceba473ff6c71d992365f76b", hash);
        var features = new Features(4, 300_000, false, false, 125_000);
        RuleSet rules = RuleSet.load("../config/rules-v1.json");
        JsonNode first = EventCodec.decode(EventCodec.decision(
            EventCodec.decode(EventCodec.envelope(current, EventCodec.source("raw", 2, 10))), features, hash, rules));
        JsonNode second = EventCodec.decode(EventCodec.decision(
            EventCodec.decode(EventCodec.envelope(replay, EventCodec.source("raw", 3, 11))), features, hash, rules));
        assertEquals("REVIEW", first.path("action").asText());
        assertEquals(65, first.path("risk_score").asInt());
        assertEquals(first.path("decision_id"), second.path("decision_id"));
        assertEquals(first.path("canonical_decision_hash"), second.path("canonical_decision_hash"));
        assertEquals("99179f919b349960774ece122ad9447e20ffacc8f33d28295baf934ce35ef5a4", first.path("canonical_decision_hash").asText());
    }
}
