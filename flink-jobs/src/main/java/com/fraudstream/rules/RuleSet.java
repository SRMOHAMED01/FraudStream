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

    private RuleSet(String version, Map<String, Integer> weights, int reviewMin, int flagMin) {
        this.version = version;
        this.weights = Map.copyOf(weights);
        this.reviewMin = reviewMin;
        this.flagMin = flagMin;
    }

    public static RuleSet load(String path) throws IOException {
        JsonNode root = new ObjectMapper().readTree(Files.readAllBytes(Path.of(path)));
        if (!root.path("experimental_synthetic_only").asBoolean(false)) {
            throw new IOException("rules file must declare experimental_synthetic_only=true");
        }
        Map<String, Integer> weights = new LinkedHashMap<>();
        root.path("weights").fields().forEachRemaining(e -> weights.put(e.getKey(), e.getValue().asInt()));
        return new RuleSet(
            root.path("version").asText(),
            weights,
            root.path("decision").path("review_min").asInt(),
            root.path("decision").path("flag_min").asInt()
        );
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

    public record Evaluation(int riskScore, String action, List<String> reasons) {}
}
