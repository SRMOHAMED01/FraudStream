package com.fraudstream.model;
public record RawRecord(byte[] payload, String topic, int partition, long offset, long brokerTimestamp) {}
