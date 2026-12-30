from __future__ import annotations

import json
import threading
from typing import Callable, Iterable

from confluent_kafka import Producer


class DeliveryTracker:
    def __init__(self):
        self.delivered = 0
        self.failed = 0
        self.lock = threading.Lock()

    def callback(self, error, message):
        with self.lock:
            if error is not None:
                self.failed += 1
            else:
                self.delivered += 1


def send_records(brokers: str, raw_topic: str, labels_topic: str, records: Iterable[dict]) -> dict:
    producer = Producer({
        "bootstrap.servers": brokers,
        "enable.idempotence": True,
        "acks": "all",
        "linger.ms": 5,
    })
    tracker = DeliveryTracker()

    for record in records:
        if record.get("malformed"):
            key = b"unknown"
            producer.produce(raw_topic, key=key, value=record["payload"], callback=tracker.callback)
            continue

        transaction = record["transaction"]
        key = transaction["account_id"].encode("utf-8")
        producer.produce(
            raw_topic,
            key=key,
            value=json.dumps(transaction, separators=(",", ":"), sort_keys=True).encode("utf-8"),
            callback=tracker.callback,
        )

        label = record["label"]
        producer.produce(
            labels_topic,
            key=label["transaction_id"].encode("utf-8"),
            value=json.dumps(label, separators=(",", ":"), sort_keys=True).encode("utf-8"),
            callback=tracker.callback,
        )

    remaining = producer.flush(timeout=30)
    if remaining:
        raise RuntimeError(f"{remaining} Kafka records remain unflushed")

    return {"delivered": tracker.delivered, "failed": tracker.failed}


def send(topic: str, key: str, value, headers=None):
    raise RuntimeError("Use send_records() for acknowledged delivery")


def flush(timeout: int = 10):
    raise RuntimeError("Use send_records() for acknowledged delivery")
