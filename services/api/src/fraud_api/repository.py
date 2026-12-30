from uuid import UUID

import psycopg
from psycopg.rows import dict_row

DECISION_COLUMNS = """
    d.decision_id, d.transaction_id, i.account_id, d.event_time,
    d.risk_score, d.action, d.reasons, d.features, d.rules_version, d.pipeline_version
"""
CASE_COLUMNS = "case_id, decision_id, status, row_version, updated_at"
TRANSITIONS = {
    "OPEN": {"IN_REVIEW", "DISMISSED"},
    "IN_REVIEW": {"RESOLVED", "DISMISSED"},
    "RESOLVED": set(),
    "DISMISSED": set(),
}


class MissingCase(LookupError):
    pass


class CaseConflict(ValueError):
    pass


class Repository:
    def __init__(self, dsn: str):
        self.dsn = dsn

    def connect(self):
        return psycopg.connect(self.dsn, row_factory=dict_row, connect_timeout=3)

    def ready(self):
        with self.connect() as connection:
            connection.execute("SELECT 1 FROM decisions LIMIT 1")
            connection.execute("SELECT 1 FROM stream_evidence LIMIT 1")

    def list_decisions(self, action, cursor, limit):
        query = f"""
            SELECT {DECISION_COLUMNS}
            FROM decisions d JOIN transaction_identity i USING (transaction_id)
            WHERE (%s::text IS NULL OR d.action = %s)
        """
        values = [action, action]
        if cursor is not None:
            query += """
                AND (d.event_time, d.decision_id) < (
                    SELECT event_time, decision_id FROM decisions WHERE decision_id = %s
                )
            """
            values.append(cursor)
        query += " ORDER BY d.event_time DESC, d.decision_id DESC LIMIT %s"
        values.append(limit + 1)
        with self.connect() as connection:
            rows = connection.execute(query, values).fetchall()
        return rows[:limit], rows[limit - 1]["decision_id"] if len(rows) > limit else None

    def get_decision(self, decision_id):
        with self.connect() as connection:
            return connection.execute(
                f"""SELECT {DECISION_COLUMNS}
                    FROM decisions d JOIN transaction_identity i USING (transaction_id)
                    WHERE d.decision_id = %s""",
                (decision_id,),
            ).fetchone()

    def list_cases(self, status, cursor: UUID | None, limit):
        with self.connect() as connection:
            rows = connection.execute(
                f"""SELECT {CASE_COLUMNS} FROM cases
                    WHERE (%s::text IS NULL OR status = %s)
                      AND (%s::uuid IS NULL OR case_id > %s)
                    ORDER BY case_id LIMIT %s""",
                (status, status, cursor, cursor, limit + 1),
            ).fetchall()
        return rows[:limit], rows[limit - 1]["case_id"] if len(rows) > limit else None

    def transition_case(self, case_id, status, expected_version, actor, reason):
        with self.connect() as connection:
            current = connection.execute(
                "SELECT status, row_version FROM cases WHERE case_id = %s FOR UPDATE",
                (case_id,),
            ).fetchone()
            if current is None:
                raise MissingCase
            previous = current["status"]
            if current["row_version"] != expected_version:
                raise CaseConflict("Case version changed")
            if status not in TRANSITIONS[previous]:
                raise CaseConflict("Case transition is unavailable")
            updated = connection.execute(
                f"""UPDATE cases SET status = %s, row_version = row_version + 1, updated_at = now()
                    WHERE case_id = %s RETURNING {CASE_COLUMNS}""",
                (status, case_id),
            ).fetchone()
            connection.execute(
                """INSERT INTO case_audit (case_id, actor_id, previous_status, new_status, reason)
                   VALUES (%s, %s, %s, %s, %s)""",
                (case_id, actor, previous, status, reason),
            )
            return updated
