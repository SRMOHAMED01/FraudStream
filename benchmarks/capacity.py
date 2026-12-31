"""Measure Kafka-to-PostgreSQL delivery on a running synthetic FraudStream stack."""

import argparse
import json
import os
import platform
import time
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import psycopg
from kafka import KafkaProducer

from fraudgen.scenarios import generate_profiles, iso_utc

RAW_TOPIC = "fraud.transactions.raw.v1"
LABEL_TOPIC = "fraud.labels.v1"
MEASURE = """
    SELECT count(*),
           percentile_cont(ARRAY[0.50, 0.95, 0.99]) WITHIN GROUP (
               ORDER BY extract(epoch FROM d.persisted_at - d.produced_at) * 1000
           )
    FROM decisions d JOIN transaction_identity t USING (transaction_id)
    WHERE t.account_id LIKE %s AND d.pipeline_version = 'online-v1'
"""


def run(count, brokers, dsn, timeout):
    run_id = uuid4()
    prefix = f"bench-{run_id.hex}-"
    start = datetime.now(timezone.utc)
    with psycopg.connect(dsn, connect_timeout=5) as connection:
        latest = connection.execute("SELECT max(event_time) FROM decisions").fetchone()[0]
        if latest is not None:
            start = max(start, latest + timedelta(seconds=1))
    clock = time.monotonic()
    producer = KafkaProducer(bootstrap_servers=brokers, acks="all", api_version_auto_timeout_ms=10_000)
    try:
        deliveries = []
        for index, row in enumerate(generate_profiles(run_id.int, count, iso_utc(start))):
            payment = row["transaction"]
            event_time = start + timedelta(milliseconds=index)
            payment["event_time"] = iso_utc(event_time)
            payment["produced_at"] = iso_utc(datetime.now(timezone.utc))
            payment["account_id"] = f"{prefix}{index // 5}"
            label = row["label"]
            label["label_available_at"] = iso_utc(event_time + timedelta(minutes=30))
            deliveries.append(producer.send(RAW_TOPIC, key=payment["account_id"].encode(),
                                            value=json.dumps(payment).encode()))
            deliveries.append(producer.send(LABEL_TOPIC, key=label["transaction_id"].encode(),
                                            value=json.dumps(label).encode()))
        producer.flush(timeout=timeout)
        for delivery in deliveries:
            delivery.get(timeout=1)
    finally:
        producer.close()

    deadline = clock + timeout
    with psycopg.connect(dsn, autocommit=True, connect_timeout=5) as connection:
        while True:
            persisted, percentiles = connection.execute(MEASURE, (prefix + "%",)).fetchone()
            if persisted >= count or time.monotonic() >= deadline:
                break
            time.sleep(0.25)
    elapsed = time.monotonic() - clock
    return {
        "run_id": run_id.hex, "requested": count, "persisted": persisted,
        "complete": count == persisted, "elapsed_seconds": round(elapsed, 3),
        "observed_payments_per_second": round(persisted / elapsed, 2),
        "publish_to_database_ms": {
            label: round(value, 2) for label, value in
            zip(("p50", "p95", "p99"), percentiles or [], strict=False)
        },
        "host": {"system": platform.system(), "machine": platform.machine(), "cpu_count": os.cpu_count()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=500)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    if not 1 <= args.count <= 5000 or args.timeout < 1:
        parser.error("count must be 1–5000 and timeout must be positive")
    brokers = os.getenv("BENCHMARK_BROKERS", "127.0.0.1:29092")
    dsn = os.getenv("BENCHMARK_DSN", "postgresql://fraud:fraud@localhost:5432/fraudstream")
    report = run(args.count, brokers, dsn, args.timeout)
    print(json.dumps(report, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
