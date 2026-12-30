package com.fraudstream.rules;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class RuleSet {
    private final String version;
    private final Map<String, Integer> weights;
    private final int reviewMin;
    private final int flagMin;
    private final long windowSeconds;
    private final long dedupSeconds;
    private final long outOfOrderSeconds;
    private final long idleSeconds;

    private RuleSet(String version, Map<String, Integer> weights, int reviewMin, int flagMin,
                    long windowSeconds, long dedupSeconds, long outOfOrderSeconds, long idleSeconds) {
        this.version = version;
        this.weights = Map.copyOf(weights);
        this.reviewMin = reviewMin;
        this.flagMin = flagMin;
        this.windowSeconds = windowSeconds;
        this.dedupSeconds = dedupSeconds;
        this.outOfOrderSeconds = outOfOrderSeconds;
        this.idleSeconds = idleSeconds;
    }

    public static RuleSet load(String path) throws IOException {
        JsonNode root = new ObjectMapper().readTree(Files.readAllBytes(Path.of(path)));
        if (!root.path("experimental_synthetic_only").asBoolean(false)) {
            throw new IOException("rules file must declare experimental_synthetic_only=true");
        }
        Map<String, Integer> weights = new LinkedHashMap<>();
        root.path("weights").fields().forEachRemaining(e -> weights.put(e.getKey(), e.getValue().asInt()));
        String version = root.path("version").asText();
        int review = root.path("decision").path("review_min").asInt(-1);
        int flag = root.path("decision").path("flag_min").asInt(-1);
        long window = root.path("feature_window_seconds").asLong();
        long dedup = root.path("dedup_ttl_seconds").asLong();
        long outOfOrder = root.path("watermark_out_of_order_seconds").asLong(-1);
        long idle = root.path("watermark_idle_seconds").asLong();
        if (version.isBlank() || review < 1 || review >= flag || flag > 100
            || window != 300 || dedup < window || outOfOrder < 0 || idle < 1
            || !weights.keySet().containsAll(List.of("DEMO_HIGH_AMOUNT", "DEMO_VELOCITY",
                "DEMO_COUNTRY_CHANGE", "DEMO_NEW_DEVICE"))
            || weights.values().stream().anyMatch(weight -> weight < 0 || weight > 100)) {
            throw new IOException("Invalid scoring policy");
        }
        return new RuleSet(version, weights, review, flag, window, dedup, outOfOrder, idle);
    }

    public Evaluation evaluate(Iterable<String> signals) {
        List<String> reasons = new ArrayList<>();
        int score = 0;
        for (String signal : signals) {
            Integer points = weights.get(signal);
            if (points == null) throw new IllegalArgumentException("Unknown synthetic signal: " + signal);
            if (!reasons.contains(signal)) {
                reasons.add(signal);
                score += points;
            }
        }
        score = Math.min(100, score);
        String action = score >= flagMin ? "FLAG" : score >= reviewMin ? "REVIEW" : "ALLOW";
        return new Evaluation(score, action, List.copyOf(reasons));
    }

    public String version() { return version; }
    public long windowSeconds() { return windowSeconds; }
    public long dedupSeconds() { return dedupSeconds; }
    public long outOfOrderSeconds() { return outOfOrderSeconds; }
    public long idleSeconds() { return idleSeconds; }

    public record Evaluation(int riskScore, String action, List<String> reasons) {}
}
