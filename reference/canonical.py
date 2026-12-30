from __future__ import annotations

import hashlib
import json
from typing import Mapping


def sha256_canonical(fields: Mapping[str, object]) -> str:
    encoded = json.dumps(dict(fields), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def transaction_input_hash(transaction: Mapping[str, object]) -> str:
    excluded = {"produced_at"}
    fields = {key: value for key, value in transaction.items() if key not in excluded}
    return sha256_canonical(fields)


def decision_hash(decision: Mapping[str, object]) -> str:
    excluded = {
        "source",
        "produced_at",
        "scored_at",
        "canonical_decision_hash",
    }
    fields = {key: value for key, value in decision.items() if key not in excluded}
    return sha256_canonical(fields)
