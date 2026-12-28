package com.fraudstream.model;
import java.util.UUID;
public record Transaction(UUID id, String accountId, long eventTimeMs, long amountMinor, String country, String deviceId) {}
