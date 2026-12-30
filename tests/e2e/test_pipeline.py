import json
import os
import time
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
    from confluent_kafka import Consumer, Producer

    broker = os.getenv("FRAUDSTREAM_TEST_BROKERS", "localhost:29092")
    api = os.getenv("FRAUDSTREAM_TEST_API", "http://localhost:8000")
    dsn = os.getenv("FRAUDSTREAM_TEST_DSN", "postgresql://fraud:fraud@localhost:5432/fraudstream")
    headers = {"Authorization": f"Bearer {os.getenv('API_DEMO_TOKEN', 'fraudstream-local-demo')}"}
    run = uuid4()
    account = f"e2e-{run}"
    start = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    records = [record["transaction"] for record in generate(run.int, 100, start)]
    for tx in records:
        tx["account_id"] = account
        tx["amount_minor"] = 90_000

    raw = "fraud.transactions.raw.v1"
    producer = Producer({"bootstrap.servers": broker, "enable.idempotence": True, "message.timeout.ms": 30_000})
    consumer = Consumer({
        "bootstrap.servers": broker, "group.id": f"e2e-{run}", "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    })
    consumer.subscribe(["fraud.transactions.invalid.v1", "fraud.transactions.late.v1"])
    positions = {}

    def send(value, tag=None):
        def delivery(error, message):
            assert error is None, error
            if tag:
                positions[tag] = (message.partition(), message.offset())

        payload = value if isinstance(value, bytes) else json.dumps(value).encode()
        producer.produce(raw, key=account.encode(), value=payload, on_delivery=delivery)

    def flush():
        assert producer.flush(35) == 0

    def count():
        with psycopg.connect(dsn) as connection:
            return connection.execute(
                """SELECT count(*) FROM decisions JOIN transaction_identity USING (transaction_id)
                   WHERE account_id = %s""", (account,),
            ).fetchone()[0]

    def ready():
        try:
            return httpx.get(f"{api}/health/ready", timeout=3).status_code == 200
        except httpx.TransportError:
            return False

    seen = set()

    def observed_rejections():
        message = consumer.poll(0.5)
        if message is not None and message.error() is None:
            event = json.loads(message.value())
            source = event["source"]
            position = (source["partition"], source["offset"])
            for tag, target in positions.items():
                if position == target and source["topic"] == raw:
                    assert event["kind"] == tag
                    seen.add(tag)
        return seen == set(positions)

    try:
        eventually(ready)
        for tx in records:
            send(tx)
        flush()
        eventually(lambda: count() == len(records))
        # The first batch has advanced this account's event-time watermark.
        time.sleep(1)
        for tx in records:
            send(tx)
        send(b'{"bad":', "INVALID")
        send({**records[0], "transaction_id": str(uuid4())}, "LATE")
        send({**records[0], "amount_minor": 90_001}, "CONFLICT")
        flush()
        eventually(observed_rejections)
        assert count() == 100
        decision_id = f"{records[-1]['transaction_id']}:rules-v1:online-v1"
        decision = httpx.get(f"{api}/v1/decisions/{decision_id}", headers=headers, timeout=5)
        assert decision.status_code == 200
        assert decision.json()["account_id"] == account
        assert decision.json()["features"]["count_prior_5m"] == 99
    finally:
        consumer.close()
