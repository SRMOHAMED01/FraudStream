import json
import os
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import psycopg
import pytest

from fraud_api.repository import Repository as ServingRepository
from fraud_api.reports import Reports
from fraudprojector.consumer import consume
from fraudprojector.evidence import EvidenceStore
from fraudprojector.repository import Repository as ProjectionRepository

RAW = "fraud.transactions.raw.v1"
SCORED = "fraud.transactions.scored.v1"
INVALID = "fraud.transactions.invalid.v1"
LATE = "fraud.transactions.late.v1"
LABELS = "fraud.labels.v1"


class SingleRecordConsumer:
    def __init__(self, payload, position, on_commit):
        self.payload = payload
        self.position = position
        self.on_commit = on_commit
        self.commits = 0
        self.was_closed = False
        self.delivered = False

    def subscribe(self, topics):
        assert self.position["topic"] in topics

    def poll(self, timeout):
        if self.delivered:
            raise KeyboardInterrupt
        self.delivered = True
        return SimpleNamespace(
            error=lambda: None,
            value=lambda: self.payload,
            topic=lambda: self.position["topic"],
            partition=lambda: self.position["partition"],
            offset=lambda: self.position["offset"],
        )

    def commit(self, message, asynchronous):
        assert not asynchronous
        self.on_commit()
        self.commits += 1
        return [SimpleNamespace(error=None)]

    def close(self):
        self.was_closed = True


def test_failed_write_does_not_commit_the_offset():
    position = {"topic": RAW, "partition": 0, "offset": 1}
    consumer = SingleRecordConsumer(b"payload", position, lambda: None)

    def fail(payload, actual_position):
        assert (payload, actual_position) == (b"payload", position)
        raise RuntimeError("database unavailable")

    with pytest.raises(RuntimeError, match="database unavailable"):
        consume(consumer, [RAW], 1, fail)
    assert consumer.commits == 0
    assert consumer.was_closed


@pytest.fixture
def dsn():
    value = os.getenv("FRAUDSTREAM_TEST_DSN")
    if not value:
        pytest.skip("Requires a migrated PostgreSQL test instance")
    return value


def test_archive_restart_after_database_commit_preserves_original_bytes(dsn):
    position = {"topic": RAW, "partition": 2, "offset": uuid4().int % (2**62)}
    payload = rb'{"amount":"bad","bytes":"\u0000"}' + bytes([255])

    def committed_bytes():
        with psycopg.connect(dsn) as connection:
            return connection.execute(
                """SELECT payload_bytes, document FROM stream_evidence
                   WHERE topic = %s AND partition_id = %s AND message_offset = %s""",
                tuple(position.values()),
            ).fetchall()

    def crash():
        assert committed_bytes() == [(payload, None)]
        raise RuntimeError("connection lost during offset commit")

    store = EvidenceStore(dsn)
    first = SingleRecordConsumer(payload, position, crash)
    with pytest.raises(RuntimeError, match="offset commit"):
        consume(first, [RAW], 1, store.append)
    assert first.commits == 0 and first.was_closed
    replay = SingleRecordConsumer(payload, position, lambda: None)
    consume(replay, [RAW], 1, store.append)
    assert replay.commits == 1 and replay.was_closed
    assert committed_bytes() == [(payload, None)]


def test_reconciliation_and_evaluation_use_independent_labels(dsn):
    archive = EvidenceStore(dsn)
    store = ProjectionRepository(dsn)
    reports = Reports(ServingRepository(dsn))
    partition = uuid4().int % (2**30)
    policy = f"evidence-test-{uuid4()}"
    sample = json.loads(Path("contracts/examples/decision.json").read_text(encoding="utf-8"))

    def append(topic, offset, payload):
        position = {"topic": topic, "partition": partition, "offset": offset}
        archive.append(payload if isinstance(payload, bytes) else json.dumps(payload).encode(), position)
        return position

    first_id = str(uuid4())
    raw = {"transaction_id": first_id, "produced_at": "2026-12-23T09:30:01Z", "amount_minor": 90000}
    first_source = append(RAW, 0, raw)
    append(RAW, 1, dict(raw, produced_at="2026-12-23T09:30:02Z"))
    invalid = append(RAW, 2, b"not JSON")
    late = append(RAW, 3, {"transaction_id": str(uuid4())})
    append(RAW, 4, {"transaction_id": str(uuid4())})
    append(INVALID, 0, {"source": invalid, "kind": "INVALID"})
    append(LATE, 0, {"source": late, "kind": "LATE"})

    first = dict(sample, transaction_id=first_id, decision_id=first_id, rules_version=policy, source=first_source)
    store.apply(first, append(SCORED, 0, first))
    label = {"transaction_id": first_id, "scenario": "account_takeover", "is_fraud": True,
             "label_available_at": "2026-12-23T10:00:00Z"}
    append(LABELS, 0, label)
    append(LABELS, 1, label)

    assert not any(row["rules_version"] == policy and row["true_positive"] for row in
                   reports.evaluation("2026-12-23T09:59:00Z")["results"])
    evaluation = reports.evaluation("2026-12-23T10:01:00Z")
    totals = next(row for row in evaluation["results"] if row["rules_version"] == policy and row["scenario"] is None)
    assert (totals["true_positive"], totals["precision"], totals["recall"]) == (1, 1.0, 1.0)

    append(LABELS, 2, dict(label, is_fraud=False, label_available_at="2026-12-23T10:02:00Z"))
    assert not any(row["rules_version"] == policy for row in reports.evaluation("2026-12-23T10:03:00Z")["results"])

    with psycopg.connect(dsn) as connection:
        result = connection.execute("""
            SELECT outcome FROM raw_payment_reconciliation WHERE partition_id = %s ORDER BY message_offset
        """, (partition,)).fetchall()
    assert result == [(outcome,) for outcome in ("scored", "replay", "invalid", "late", "unresolved")]
    summary = reports.reconciliation()
    assert summary["raw_records"] == sum(summary["outcomes"].values())
    assert summary["serving_latency"]["samples"] >= 1
