import random, uuid, datetime

def generate(seed, count, start_time):
    rng = random.Random(seed)
    dt = datetime.datetime.fromisoformat(start_time.replace("Z","+00:00"))
    for i in range(count):
        acct = f"acct-{rng.randint(1,20):03d}"
        amt = rng.choice([1000, 2500, 5000, 12500, 50000])
        is_fraud = rng.random() < 0.1
        scenario = "high_amount" if is_fraud and amt >= 50000 else "normal"
        tx = None
        yield {"transaction": {
            "transaction_id": str(uuid.uuid4()),
            "account_id": acct,
            "merchant_id": f"merchant-{rng.randint(1,10)}",
            "event_time": (dt + datetime.timedelta(seconds=i)).isoformat().replace("+00:00","Z"),
            "produced_at": (dt + datetime.timedelta(seconds=i, milliseconds=500)).isoformat().replace("+00:00","Z"),
            "amount_minor": amt,
            "currency": "MAD",
            "country": rng.choice(["MA","FR","ES"]),
            "channel": rng.choice(["WEB","MOBILE"]),
            "device_id": f"dev-{rng.randint(1,15)}",
        }, "is_fraud": is_fraud, "scenario": scenario}
