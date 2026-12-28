package com.fraudstream.model;
public record Decision(String id, String transactionId, int riskScore, String action) {}
