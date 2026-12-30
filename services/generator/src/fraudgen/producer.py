from __future__ import annotations

import json
import time
from typing import Iterable


class DeliveryTracker:
    def __init__(self):
        self.delivered = 0
        self.failed = 0

    def callback(self, error, message):
        if error is not None:
            self.failed += 1
        else:
            self.delivered += 1


def send_records(brokers: str, raw_topic: str, labels_topic: str, records: Iterable[dict]) -> dict:
    from confluent_kafka import Producer

    producer = Producer({
        "bootstrap.servers": brokers,
        "enable.idempotence": True,
        "acks": "all",
        "linger.ms": 5,
        "message.timeout.ms": 30_000,
    })
    tracker = DeliveryTracker()

    def publish(topic, key, payload):
        deadline = time.monotonic() + 30
        while True:
            try:
                producer.produce(topic, key=key, value=payload, callback=tracker.callback)
                break
            except BufferError:
                if time.monotonic() >= deadline:
                    raise
                producer.poll(0.25)
        producer.poll(0)

    for record in records:
        if record.get("malformed"):
            publish(raw_topic, b"unknown", record["payload"])
            continue

        transaction = record["transaction"]
        key = transaction["account_id"].encode("utf-8")
        publish(
            raw_topic,
            key,
            json.dumps(transaction, separators=(",", ":"), sort_keys=True).encode("utf-8"),
        )

        label = record["label"]
        publish(
            labels_topic,
            label["transaction_id"].encode("utf-8"),
            json.dumps(label, separators=(",", ":"), sort_keys=True).encode("utf-8"),
        )

    remaining = producer.flush(35)
    if remaining:
        raise RuntimeError(f"{remaining} Kafka records remain unflushed")

    return {"delivered": tracker.delivered, "failed": tracker.failed}
