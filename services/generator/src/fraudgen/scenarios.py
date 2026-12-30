from __future__ import annotations

import datetime as dt
import random
import uuid
from typing import Iterator

NAMESPACE = uuid.UUID("d0c9c5d7-f2df-46eb-ae16-0aa3f7528b72")
PROFILES = (
    "ordinary_spending",
    "high_amount_fraud",
    "velocity_fraud",
    "account_takeover",
    "card_testing",
    "legitimate_travel",
    "legitimate_high_amount",
)


def iso_utc(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def generate(seed: int, count: int, start_time: str) -> Iterator[dict]:
    if count < 0:
        raise ValueError("count must be non-negative")

    rng = random.Random(seed)
    start = dt.datetime.fromisoformat(start_time.replace("Z", "+00:00")).astimezone(dt.timezone.utc)

    for i in range(count):
        account_index = rng.randint(1, 20)
        account_id = f"acct-{account_index:03d}"
        amount = rng.choice([1000, 2500, 5000, 12500, 50000, 90000])
        country = rng.choice(["MA", "MA", "MA", "MA", "FR", "ES"])
        channel = rng.choice(["WEB", "MOBILE", "POS", "ATM"])
        is_fraud = amount >= 50000 and rng.random() < 0.35
        scenario = "high_amount" if is_fraud else "normal"

        event_time = start + dt.timedelta(seconds=i)
        produced_time = event_time + dt.timedelta(milliseconds=500)
        transaction_id = str(uuid.uuid5(NAMESPACE, f"{seed}:{i}:{account_id}:{iso_utc(event_time)}"))

        transaction = {
            "schema_version": 1,
            "transaction_id": transaction_id,
            "account_id": account_id,
            "merchant_id": f"merchant-{rng.randint(1, 10):02d}",
            "event_time": iso_utc(event_time),
            "produced_at": iso_utc(produced_time),
            "amount_minor": amount,
            "currency": "MAD",
            "country": country,
            "channel": channel,
            "device_id": f"dev-{rng.randint(1, 15):02d}",
        }

        yield {
            "transaction": transaction,
            "label": {
                "transaction_id": transaction_id,
                "is_fraud": is_fraud,
                "scenario": scenario,
                "label_available_at": iso_utc(produced_time + dt.timedelta(minutes=30)),
            },
            "is_fraud": is_fraud,
            "scenario": scenario,
        }


def generate_profiles(seed: int, count: int, start_time: str) -> Iterator[dict]:
    """Generate distinct account histories with a labeled payment at the end of each group."""
    if count < 0:
        raise ValueError("count must be non-negative")
    start = dt.datetime.fromisoformat(start_time.replace("Z", "+00:00"))
    if start.tzinfo is None:
        raise ValueError("start_time must include a UTC offset")
    run = uuid.uuid5(NAMESPACE, f"profiles-v1:{seed}:{iso_utc(start)}")
    rng = random.Random(seed)
    for index in range(count):
        group, step = divmod(index, 5)
        profile = PROFILES[group % len(PROFILES)]
        final = step == 4
        event_time = start + dt.timedelta(milliseconds=index * 100)
        account = f"sim-{run.hex}-{group}"
        if profile == "legitimate_high_amount" and step < 2:
            account += "-secondary"
        produced_at = event_time + dt.timedelta(milliseconds=500)
        fraud = final and profile in {"high_amount_fraud", "velocity_fraud", "account_takeover", "card_testing"}
        transaction_id = str(uuid.uuid5(run, str(index)))
        amount = rng.choice([1000, 2500, 5000, 12500])
        if final and profile in {"high_amount_fraud", "legitimate_high_amount"}:
            amount = 90_000
        if profile == "card_testing":
            amount = rng.choice([100, 200, 300])
        foreign = final and profile in {"account_takeover", "legitimate_travel"}
        unfamiliar_device = final and profile in {"account_takeover", "card_testing"}
        scenario = profile if final else "ordinary_spending"
        yield {
            "transaction": {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "account_id": account,
                "merchant_id": f"merchant-{index % 10:02d}",
                "event_time": iso_utc(event_time),
                "produced_at": iso_utc(produced_at),
                "amount_minor": amount,
                "currency": "MAD",
                "country": "FR" if foreign else "MA",
                "channel": "WEB" if unfamiliar_device else "POS",
                "device_id": "new-device" if unfamiliar_device else "known-device",
            },
            "label": {
                "transaction_id": transaction_id,
                "is_fraud": fraud,
                "scenario": scenario,
                "label_available_at": iso_utc(produced_at + dt.timedelta(minutes=30)),
            },
            "is_fraud": fraud,
            "scenario": scenario,
        }
