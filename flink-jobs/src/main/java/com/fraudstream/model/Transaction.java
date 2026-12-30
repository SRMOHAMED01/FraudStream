package com.fraudstream.model;

import java.util.UUID;

public record Transaction(
    UUID transactionId,
    String accountId,
    String merchantId,
    long eventTimeMs,
    long producedAtMs,
    long amountMinor,
    String currency,
    String country,
    String channel,
    String deviceId
) {}
