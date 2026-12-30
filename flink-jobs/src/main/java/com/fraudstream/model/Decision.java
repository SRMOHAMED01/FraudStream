package com.fraudstream.model;

import java.util.List;
import java.util.Map;

public record Decision(
    String decisionId,
    String transactionId,
    String accountId,
    String rulesVersion,
    String pipelineVersion,
    long eventTimeMs,
    long producedAtMs,
    long scoredAtMs,
    int riskScore,
    String action,
    List<String> reasons,
    Map<String, Object> features,
    String canonicalInputHash,
    String canonicalDecisionHash,
    String channel
) {}
