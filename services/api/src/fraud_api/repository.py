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
            connection.execute("SELECT 1 FROM analyst_profiles LIMIT 1")

    def list_decisions(self, action, cursor, limit, query_prefix=None):
        query = f"""
            SELECT {DECISION_COLUMNS}
            FROM decisions d JOIN transaction_identity i USING (transaction_id)
            WHERE (%s::text IS NULL OR d.action = %s)
        """
        values = [action, action]
        if query_prefix:
            query += """
                AND (starts_with(lower(i.account_id), lower(%s))
                     OR starts_with(d.transaction_id::text, lower(%s)))
            """
            values.extend((query_prefix, query_prefix))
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

    def list_cases(self, status, cursor: UUID | None, limit, query_prefix=None):
        query = """
            SELECT c.case_id, c.decision_id, c.status, c.row_version, c.updated_at,
                   d.action, d.risk_score, i.account_id
            FROM cases c
            JOIN decisions d USING (decision_id)
            JOIN transaction_identity i USING (transaction_id)
            WHERE (%s::text IS NULL OR c.status = %s)
        """
        values = [status, status]
        if query_prefix:
            query += """
                AND (starts_with(lower(i.account_id), lower(%s))
                     OR starts_with(c.case_id::text, lower(%s)))
            """
            values.extend((query_prefix, query_prefix))
        if cursor is not None:
            query += """
                AND (-d.risk_score, c.case_id) > (
                    SELECT -previous.risk_score, anchor.case_id
                    FROM cases anchor JOIN decisions previous USING (decision_id)
                    WHERE anchor.case_id = %s
                )
            """
            values.append(cursor)
        query += " ORDER BY d.risk_score DESC, c.case_id LIMIT %s"
        values.append(limit + 1)
        with self.connect() as connection:
            rows = connection.execute(query, values).fetchall()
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

    def case_audit(self, case_id):
        with self.connect() as connection:
            return connection.execute(
                """SELECT actor_id, previous_status, new_status, occurred_at, reason
                   FROM case_audit WHERE case_id = %s
                   ORDER BY occurred_at DESC, audit_id DESC LIMIT 50""", (case_id,),
            ).fetchall()

    def profile(self, actor, default):
        with self.connect() as connection:
            return connection.execute(
                "SELECT display_name, timezone, start_page FROM analyst_profiles WHERE actor_id = %s",
                (actor,),
            ).fetchone() or default

    def save_profile(self, actor, profile):
        with self.connect() as connection:
            return connection.execute("""
                INSERT INTO analyst_profiles (actor_id, display_name, timezone, start_page)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (actor_id) DO UPDATE SET
                    display_name = excluded.display_name,
                    timezone = excluded.timezone,
                    start_page = excluded.start_page
                RETURNING display_name, timezone, start_page
            """, (actor, profile["display_name"], profile["timezone"], profile["start_page"])).fetchone()

    def trace(self, transaction_id):
        with self.connect() as connection:
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            decisions = connection.execute("""
                SELECT d.decision_id, d.event_time, d.persisted_at, d.action, d.risk_score, i.account_id, d.reasons
                FROM decisions d JOIN transaction_identity i USING (transaction_id)
                WHERE d.transaction_id = %s ORDER BY d.event_time DESC, d.decision_id LIMIT 25
            """, (transaction_id,)).fetchall()
            cases = connection.execute("""
                SELECT c.case_id, c.status, c.updated_at
                FROM cases c JOIN decisions d USING (decision_id)
                WHERE d.transaction_id = %s ORDER BY c.updated_at DESC, c.case_id LIMIT 25
            """, (transaction_id,)).fetchall()
            receipts = connection.execute("""
                SELECT partition_id, message_offset, outcome
                FROM raw_payment_reconciliation WHERE transaction_id = %s
                ORDER BY partition_id, message_offset DESC LIMIT 50
            """, (str(transaction_id),)).fetchall()
        return {"decisions": decisions, "cases": cases, "receipts": receipts}
