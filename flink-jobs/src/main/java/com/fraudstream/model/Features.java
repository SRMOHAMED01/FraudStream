package com.fraudstream.model;
public record Features(int countPrior5m, long sumPrior5m, boolean newDevice, boolean countryChange, long amountMinor) {}
