from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import json


@dataclass(frozen=True)
class ProjectionResult:
    status: Literal["INSERTED", "DUPLICATE", "CONFLICT"]
    reason_code: str | None = None


class Repository:
    def __init__(self, dsn: str):
        self.dsn = dsn

    def apply(self, decision: dict, position: dict) -> ProjectionResult:
        import psycopg

        transaction_id = decision["transaction_id"]
        account_id = decision["account_id"]
        input_hash = decision["canonical_input_hash"]
        decision_id = decision["decision_id"]
        canonical_hash = decision["canonical_decision_hash"]

        with psycopg.connect(self.dsn) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT account_id, canonical_input_hash FROM transaction_identity WHERE transaction_id = %s",
                    (transaction_id,),
                )
                identity = cursor.fetchone()
                if identity:
                    existing_account, existing_hash = identity
                    if existing_account != account_id or existing_hash != input_hash:
                        cursor.execute(
                            "INSERT INTO projection_conflicts (decision_id, transaction_id, reason_code, incoming_hash, existing_hash, source_topic, source_partition, source_offset) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                            (decision_id, transaction_id, "IDENTITY_OR_INPUT_HASH_MISMATCH", input_hash, existing_hash,
                             position["topic"], position["partition"], position["offset"]),
                        )
                        return ProjectionResult("CONFLICT", "IDENTITY_OR_INPUT_HASH_MISMATCH")
                else:
                    cursor.execute(
                        "INSERT INTO transaction_identity (transaction_id, account_id, canonical_input_hash) VALUES (%s,%s,%s)",
                        (transaction_id, account_id, input_hash),
                    )

                cursor.execute(
                    "SELECT canonical_hash FROM decisions WHERE decision_id = %s",
                    (decision_id,),
                )
                stored = cursor.fetchone()
                if stored:
                    if stored[0] != canonical_hash:
                        cursor.execute(
                            "INSERT INTO projection_conflicts (decision_id, transaction_id, reason_code, incoming_hash, existing_hash, source_topic, source_partition, source_offset) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                            (decision_id, transaction_id, "DECISION_HASH_MISMATCH", canonical_hash, stored[0],
                             position["topic"], position["partition"], position["offset"]),
                        )
                        return ProjectionResult("CONFLICT", "DECISION_HASH_MISMATCH")
                    return ProjectionResult("DUPLICATE")

                cursor.execute(
                    """INSERT INTO decisions
                    (decision_id, transaction_id, rules_version, pipeline_version, canonical_hash,
                     event_time, produced_at, scored_at, risk_score, action, reasons, features,
                     source_topic, source_partition, source_offset)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb,%s,%s,%s)
                    ON CONFLICT (decision_id) DO NOTHING""",
                    (
                        decision_id, transaction_id, decision["rules_version"], decision["pipeline_version"], canonical_hash,
                        decision["event_time"], decision["produced_at"], decision["scored_at"], decision["risk_score"],
                        decision["action"], json.dumps(decision["reasons"]),
                        json.dumps(decision["features"]), position["topic"], position["partition"], position["offset"],
                    ),
                )

                decision_inserted = cursor.rowcount == 1
                if decision_inserted and decision["action"] in ("REVIEW", "FLAG"):
                    import uuid
                    cursor.execute(
                        "INSERT INTO cases (case_id, decision_id) VALUES (%s,%s) ON CONFLICT (decision_id) DO NOTHING",
                        (str(uuid.uuid5(uuid.UUID("d0c9c5d7-f2df-46eb-ae16-0aa3f7528b72"), decision_id)), decision_id),
                    )

                return ProjectionResult("INSERTED" if decision_inserted else "DUPLICATE")
