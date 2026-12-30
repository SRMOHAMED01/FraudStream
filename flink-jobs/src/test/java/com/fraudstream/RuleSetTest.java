package com.fraudstream;

import com.fraudstream.rules.RuleSet;
import org.junit.jupiter.api.Test;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;

class RuleSetTest {
    private RuleSet rules() throws Exception {
        Path root = Path.of("..").toAbsolutePath().normalize();
        Path config = Files.exists(root.resolve("config/rules-v1.json"))
            ? root.resolve("config/rules-v1.json")
            : Path.of("../config/rules-v1.json");
        return RuleSet.load(config.toString());
    }

    @Test void allowWithoutSignals() throws Exception {
        RuleSet.Evaluation result = rules().evaluate(List.of());
        assertEquals(0, result.riskScore());
        assertEquals("ALLOW", result.action());
    }

    @Test void reviewAtFortyOrMore() throws Exception {
        RuleSet.Evaluation result = rules().evaluate(List.of("DEMO_VELOCITY", "DEMO_NEW_DEVICE"));
        assertEquals(45, result.riskScore());
        assertEquals("REVIEW", result.action());
    }

    @Test void flagAtSeventyFiveOrMore() throws Exception {
        RuleSet.Evaluation result = rules().evaluate(List.of("DEMO_HIGH_AMOUNT", "DEMO_VELOCITY", "DEMO_COUNTRY_CHANGE"));
        assertEquals(85, result.riskScore());
        assertEquals("FLAG", result.action());
    }

    @Test void duplicatesDoNotDoubleScore() throws Exception {
        RuleSet.Evaluation result = rules().evaluate(List.of("DEMO_HIGH_AMOUNT", "DEMO_HIGH_AMOUNT"));
        assertEquals(35, result.riskScore());
    }

    @Test void unknownSignalFailsClosed() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> rules().evaluate(List.of("UNKNOWN")));
    }
}
