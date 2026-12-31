import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from fraudgen.scenarios import generate

pytestmark = pytest.mark.live


def eventually(check, seconds=90):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if check():
            return
        time.sleep(0.5)
    pytest.fail(f"Timed out waiting for {check.__name__}")


def test_transactions_replay_and_rejections():
    import httpx
    import psycopg
    from kafka import KafkaConsumer, KafkaProducer

    broker = os.getenv("FRAUDSTREAM_TEST_BROKERS", "127.0.0.1:29092")
    api = os.getenv("FRAUDSTREAM_TEST_API", "http://localhost:8000")
    dsn = os.getenv("FRAUDSTREAM_TEST_DSN", "postgresql://fraud:fraud@localhost:5432/fraudstream")
    headers = {"Authorization": f"Bearer {os.getenv('API_DEMO_TOKEN', 'fraudstream-local-demo')}"}

    def ready():
        try:
            return httpx.get(f"{api}/health/ready", timeout=3).status_code == 200
        except httpx.TransportError:
            return False

    eventually(ready)
    recent = httpx.get(f"{api}/v1/decisions", params={"limit": 1}, headers=headers, timeout=5)
    recent.raise_for_status()
    overview = httpx.get(f"{api}/v1/reports/overview", headers=headers, timeout=5)
    overview.raise_for_status()
    initial_decisions = sum(overview.json()["actions"].values())
    start = datetime.now(timezone.utc)
    if rows := recent.json()["items"]:
        start = max(start, datetime.fromisoformat(rows[0]["event_time"]) + timedelta(seconds=1))
    run = uuid4()
    account = f"e2e-{run}"
    generated = list(generate(run.int, 100, start.isoformat()))
    records = [record["transaction"] for record in generated]
    for tx in records:
        tx["account_id"] = account
        tx["amount_minor"] = 90_000

    raw = "fraud.transactions.raw.v1"
    producer = KafkaProducer(
        bootstrap_servers=broker, acks="all", request_timeout_ms=30_000, api_version_auto_timeout_ms=10_000,
    )
    consumer = KafkaConsumer(
        "fraud.transactions.invalid.v1", "fraud.transactions.late.v1",
        bootstrap_servers=broker, group_id=f"e2e-{run}", auto_offset_reset="earliest",
        enable_auto_commit=False, api_version_auto_timeout_ms=10_000,
    )
    positions = {}
    deliveries = []

    def send(value, tag=None):
        payload = value if isinstance(value, bytes) else json.dumps(value).encode()
        deliveries.append((tag, producer.send(raw, key=account.encode(), value=payload)))

    def flush():
        producer.flush(35)
        for tag, future in deliveries:
            record = future.get(timeout=5)
            if tag:
                positions[tag] = (record.partition, record.offset)
        deliveries.clear()

    def count():
        with psycopg.connect(dsn) as connection:
            return connection.execute(
                """SELECT count(*) FROM decisions JOIN transaction_identity USING (transaction_id)
                   WHERE account_id = %s""", (account,),
            ).fetchone()[0]

    seen = set()

    def observed_rejections():
        for partition in consumer.poll(timeout_ms=500).values():
            for message in partition:
                event = json.loads(message.value)
                source = event["source"]
                position = (source["partition"], source["offset"])
                for tag, target in positions.items():
                    if position == target and source["topic"] == raw:
                        assert event["kind"] == tag
                        seen.add(tag)
        return seen == set(positions)

    def archived_rejections():
        with psycopg.connect(dsn) as connection:
            return all(
                connection.execute("""
                    SELECT outcome FROM raw_payment_reconciliation
                    WHERE partition_id = %s AND message_offset = %s
                """, position).fetchone() == (tag.lower(),)
                for tag, position in positions.items()
            )

    try:
        for tx in records:
            send(tx)
        for item in generated:
            label = item["label"]
            deliveries.append((None, producer.send(
                "fraud.labels.v1", key=label["transaction_id"].encode(), value=json.dumps(label).encode(),
            )))
        flush()
        eventually(lambda: count() == len(records))
        verify_watermark(records[0]["event_time"])
        for tx in records:
            send(tx)
        send(b'{"bad":', "INVALID")
        send({**records[0], "transaction_id": str(uuid4())}, "LATE")
        send({**records[0], "amount_minor": 90_001}, "CONFLICT")
        flush()
        eventually(observed_rejections)
        eventually(archived_rejections)
        assert count() == 100
        decision_id = f"{records[-1]['transaction_id']}:rules-v1:online-v1"
        decision = httpx.get(f"{api}/v1/decisions/{decision_id}", headers=headers, timeout=5)
        assert decision.status_code == 200
        assert decision.json()["account_id"] == account
        assert decision.json()["features"]["count_prior_5m"] == 99
        lookup = httpx.get(
            f"{api}/v1/decisions", headers=headers,
            params={"q": records[-1]["transaction_id"][:12].upper(), "limit": 2}, timeout=5,
        )
        lookup.raise_for_status()
        assert [item["decision_id"] for item in lookup.json()["items"]] == [decision_id]

        def case_page(cursor=None):
            params = {"q": account, "status": "OPEN", "limit": 2}
            if cursor is not None:
                params["cursor"] = cursor
            response = httpx.get(f"{api}/v1/cases", headers=headers, params=params, timeout=5)
            response.raise_for_status()
            return response.json()

        first = case_page()
        assert first["next_cursor"] is not None
        cases = first["items"] + case_page(first["next_cursor"])["items"]
        assert len({item["case_id"] for item in cases}) == 4
        assert all(item["account_id"] == account for item in cases)
        scores = [item["risk_score"] for item in cases]
        assert scores == sorted(scores, reverse=True)

        report = httpx.get(f"{api}/v1/reports/reconciliation", headers=headers, timeout=5)
        assert report.status_code == 200
        assert report.json()["raw_records"] >= 203
        with psycopg.connect(dsn) as connection:
            assert connection.execute("""
                SELECT has_table_privilege('fraud_history', 'decisions', 'INSERT'),
                       has_column_privilege('fraud_api', 'stream_evidence', 'payload_bytes', 'SELECT')
            """).fetchone() == (False, False)

        if os.getenv("FRAUDSTREAM_TEST_RESTART") == "1":
            verify_checkpoint_recovery(send, flush, count, records, api, headers)

        def history_published():
            history = httpx.get(f"{api}/v1/reports/history", headers=headers, timeout=5)
            if not history.is_success:
                return False
            snapshot = history.json()
            return snapshot["decisions"] >= initial_decisions + len(records) and bool(snapshot["hourly"])

        eventually(history_published)
    finally:
        consumer.close()
        producer.close()


def active_flink_job():
    import httpx

    flink = os.getenv("FRAUDSTREAM_TEST_FLINK", "http://localhost:8081")
    jobs = httpx.get(f"{flink}/jobs/overview", timeout=5)
    jobs.raise_for_status()
    job = next(job for job in jobs.json()["jobs"] if job["state"] == "RUNNING")
    return f"{flink}/jobs/{job['jid']}"


def verify_watermark(first_event_time):
    import httpx

    endpoint = active_flink_job()
    details = httpx.get(endpoint, timeout=5)
    details.raise_for_status()
    scorer = next(vertex for vertex in details.json()["vertices"] if "Score by account" in vertex["name"])
    target = int(datetime.fromisoformat(first_event_time).timestamp() * 1000)

    def reached_first_event():
        response = httpx.get(f"{endpoint}/vertices/{scorer['id']}/subtasks/0/metrics",
                             params={"get": "currentInputWatermark"}, timeout=5)
        return response.is_success and any(int(metric["value"]) >= target for metric in response.json())

    eventually(reached_first_event)


def verify_checkpoint_recovery(send, flush, count, records, api, headers):
    import httpx

    endpoint = active_flink_job()

    def checkpoints():
        try:
            response = httpx.get(f"{endpoint}/checkpoints", timeout=5)
            return response.json() if response.is_success else {}
        except httpx.TransportError:
            return {}

    before = checkpoints().get("counts", {}).get("completed", 0)
    eventually(lambda: checkpoints().get("counts", {}).get("completed", 0) > before)
    last_restore = checkpoints().get("latest", {}).get("restored")
    subprocess.run(["docker", "compose", "-f", "infra/compose.yml", "restart", "taskmanager"],
                   check=True, timeout=60)

    def restored():
        result = checkpoints().get("latest", {}).get("restored")
        return result is not None and result != last_restore

    eventually(restored, seconds=120)

    previous = records[-1]
    event_time = datetime.fromisoformat(previous["event_time"]) + timedelta(seconds=1)
    following = {
        **previous,
        "transaction_id": str(uuid4()),
        "event_time": event_time.isoformat(),
        "produced_at": (event_time + timedelta(milliseconds=500)).isoformat(),
    }
    send(following)
    flush()
    eventually(lambda: count() == len(records) + 1)
    decision_id = f"{following['transaction_id']}:rules-v1:online-v1"
    decision = httpx.get(f"{api}/v1/decisions/{decision_id}", headers=headers, timeout=5)
    assert decision.status_code == 200
    assert decision.json()["features"]["count_prior_5m"] == len(records)
