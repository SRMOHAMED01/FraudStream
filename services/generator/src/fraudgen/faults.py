from __future__ import annotations

import copy
import datetime as dt
import random
from typing import Iterable, Iterator


def inject(
    records: Iterable[dict],
    seed: int = 42,
    duplicate_rate: float = 0.0,
    malformed_rate: float = 0.0,
    late_rate: float = 0.0,
) -> Iterator[dict]:
    for name, rate in (
        ("duplicate_rate", duplicate_rate),
        ("malformed_rate", malformed_rate),
        ("late_rate", late_rate),
    ):
        if not 0 <= rate <= 1:
            raise ValueError(f"{name} must be between 0 and 1")

    rng = random.Random(seed)
    for record in records:
        variant = copy.deepcopy(record)
        roll = rng.random()

        if roll < malformed_rate:
            variant["malformed"] = True
            variant["payload"] = b'{"schema_version":1,"broken":true'
            yield variant
            continue

        if roll < malformed_rate + late_rate:
            event_time = dt.datetime.fromisoformat(
                variant["transaction"]["event_time"].replace("Z", "+00:00")
            )
            late_time = event_time - dt.timedelta(seconds=60)
            variant["transaction"]["event_time"] = late_time.isoformat(timespec="milliseconds").replace("+00:00", "Z")
            variant["late_injected"] = True

        yield variant

        if rng.random() < duplicate_rate:
            duplicate = copy.deepcopy(variant)
            duplicate["duplicate_injected"] = True
            yield duplicate
