import json
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request

from .security import current_principal

router = APIRouter(prefix="/v1/reports", dependencies=[Depends(current_principal)])

LABELS_AND_DECISIONS = """
    WITH label_records AS MATERIALIZED (
        SELECT document, lower(document ->> 'transaction_id') AS transaction_id
        FROM stream_evidence
        WHERE topic = 'fraud.labels.v1'
          AND pg_input_is_valid(document ->> 'transaction_id', 'uuid')
          AND jsonb_typeof(document -> 'is_fraud') = 'boolean'
          AND jsonb_typeof(document -> 'scenario') = 'string'
          AND nullif(document ->> 'scenario', '') IS NOT NULL
          AND CASE WHEN pg_input_is_valid(document ->> 'label_available_at', 'timestamp with time zone')
                   THEN (document ->> 'label_available_at')::timestamptz <= %(as_of)s
                   ELSE false END
    ), canonical_labels AS (
        SELECT transaction_id, min(document ->> 'scenario') AS scenario,
               bool_or((document ->> 'is_fraud')::boolean) AS is_fraud,
               count(DISTINCT document) > 1 AS conflicted
        FROM label_records GROUP BY transaction_id
    ), decision_labels AS (
        SELECT d.rules_version, d.pipeline_version, d.action <> 'ALLOW' AS flagged,
               l.scenario, l.is_fraud, l.conflicted
        FROM decisions d
        LEFT JOIN canonical_labels l ON l.transaction_id = d.transaction_id::text
        WHERE d.scored_at <= %(as_of)s
    )
"""

EVALUATE = LABELS_AND_DECISIONS + """
    SELECT rules_version, pipeline_version, scenario,
           count(*) FILTER (WHERE flagged AND is_fraud) AS true_positive,
           count(*) FILTER (WHERE flagged AND NOT is_fraud) AS false_positive,
           count(*) FILTER (WHERE NOT flagged AND is_fraud) AS false_negative,
           count(*) FILTER (WHERE NOT flagged AND NOT is_fraud) AS true_negative
    FROM decision_labels
    WHERE conflicted = false
    GROUP BY GROUPING SETS ((rules_version, pipeline_version), (rules_version, pipeline_version, scenario))
    ORDER BY rules_version, pipeline_version, scenario NULLS FIRST
"""

COVERAGE = LABELS_AND_DECISIONS + """
    SELECT count(*) AS decisions,
           count(*) FILTER (WHERE conflicted = false) AS labeled_decisions,
           count(*) FILTER (WHERE conflicted) AS conflicting_labels,
           count(*) FILTER (WHERE conflicted IS NULL) AS unlabeled_decisions,
           (SELECT count(*) FROM canonical_labels l WHERE NOT l.conflicted
              AND NOT EXISTS (
                  SELECT 1 FROM decisions d WHERE d.scored_at <= %(as_of)s
                    AND d.transaction_id::text = l.transaction_id
              )) AS available_labels_without_decision,
           (SELECT count(*) FROM canonical_labels) AS available_label_ids
    FROM decision_labels
"""


def ratio(numerator, denominator):
    return round(numerator / denominator, 4) if denominator else None


class Reports:
    def __init__(self, repository):
        self.repository = repository

    def reconciliation(self):
        with self.repository.connect() as connection:
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            outcomes = connection.execute("""
                SELECT outcome, count(*) AS total FROM raw_payment_reconciliation GROUP BY outcome
            """).fetchall()
            gaps = connection.execute("""
                SELECT count(DISTINCT document ->> 'decision_id') AS archived_decisions_missing_from_postgres
                FROM stream_evidence evidence
                WHERE evidence.topic = 'fraud.transactions.scored.v1'
                  AND NOT EXISTS (
                      SELECT 1 FROM decisions d WHERE d.decision_id = evidence.document ->> 'decision_id'
                  )
            """).fetchone()
            topics = connection.execute("""
                SELECT topic, count(*) AS records FROM stream_evidence GROUP BY topic ORDER BY topic
            """).fetchall()
            timing = connection.execute("""
                SELECT count(*) AS samples,
                       round(percentile_cont(0.95) WITHIN GROUP (
                           ORDER BY extract(epoch FROM persisted_at - scored_at) * 1000
                       )::numeric, 2) AS p95_score_to_database_ms
                FROM decisions WHERE persisted_at >= scored_at
            """).fetchone()
        counts = {row["outcome"]: row["total"] for row in outcomes}
        return {"raw_records": sum(counts.values()), "outcomes": counts, "archived_topics": topics,
                "projection": gaps, "serving_latency": timing}

    def evaluation(self, as_of):
        with self.repository.connect() as connection:
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            cutoff = as_of or connection.execute("SELECT now() AS cutoff").fetchone()["cutoff"]
            params = {"as_of": cutoff}
            rows = connection.execute(EVALUATE, params).fetchall()
            coverage = connection.execute(COVERAGE, params).fetchone()
        for row in rows:
            true_positive = row["true_positive"]
            row["precision"] = ratio(true_positive, true_positive + row["false_positive"])
            row["recall"] = ratio(true_positive, true_positive + row["false_negative"])
        return {"as_of": cutoff, "coverage": coverage, "results": rows}


@router.get("/reconciliation")
def reconciliation(request: Request):
    return Reports(request.app.state.repository).reconciliation()


@router.get("/evaluation")
def evaluation(request: Request, as_of: datetime | None = None):
    if as_of is not None and as_of.utcoffset() is None:
        raise HTTPException(422, "as_of must include a UTC offset")
    return Reports(request.app.state.repository).evaluation(as_of)


@router.get("/overview")
def overview(request: Request):
    with request.app.state.repository.connect() as connection:
        connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        actions = dict.fromkeys(("ALLOW", "REVIEW", "FLAG"), 0)
        cases = dict.fromkeys(("OPEN", "IN_REVIEW", "RESOLVED", "DISMISSED"), 0)
        for row in connection.execute("SELECT action, count(*) AS total FROM decisions GROUP BY action"):
            actions[row["action"]] = row["total"]
        for row in connection.execute("SELECT status, count(*) AS total FROM cases GROUP BY status"):
            cases[row["status"]] = row["total"]
    return {"actions": actions, "cases": cases}


@router.get("/history")
def history(request: Request):
    root = Path(request.app.state.settings.history_root)
    try:
        return json.loads((root / "latest.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"published_at": None, "evidence_records": 0, "decisions": 0, "hourly": []}
