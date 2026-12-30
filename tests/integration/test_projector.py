import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest

from fraud_api.repository import CaseConflict, Repository as ApiRepository
from fraudprojector.repository import Repository
from fraudprojector.settings import ProjectorSettings


def test_projector_default_topic():
    assert ProjectorSettings().topic == "fraud.transactions.scored.v1"


def test_postgres_replay_conflicts_and_case_audit():
    dsn = os.getenv("FRAUDSTREAM_TEST_DSN")
    if not dsn:
        pytest.skip("Requires a migrated PostgreSQL test instance")
    store = Repository(dsn)
    api = ApiRepository(dsn)
    transaction_id = uuid4()
    sample = json.loads(Path("contracts/examples/decision.json").read_text(encoding="utf-8"))
    data = {**sample, "transaction_id": str(transaction_id), "decision_id": str(transaction_id)}
    position = {"topic": f"test-{transaction_id}", "partition": 0, "offset": 0}

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: store.apply(data, position).status, range(2)))
    assert sorted(results) == ["DUPLICATE", "INSERTED"]
    changed = dict(data, canonical_decision_hash="f" * 64)
    for _ in range(2):
        assert store.apply(changed, {**position, "offset": 1}).status == "CONFLICT"

    assert api.get_decision(data["decision_id"])["risk_score"] == sample["risk_score"]
    with psycopg.connect(dsn) as connection:
        cases = connection.execute(
            "SELECT case_id FROM cases WHERE decision_id = %s", (data["decision_id"],),
        ).fetchall()
        assert len(cases) == 1
        assert connection.execute(
            "SELECT count(*) FROM projection_conflicts WHERE decision_id = %s", (data["decision_id"],),
        ).fetchone() == (1,)

    case_id = cases[0][0]
    assert api.transition_case(case_id, "IN_REVIEW", 0, "test-analyst", "review")["row_version"] == 1
    with pytest.raises(CaseConflict):
        api.transition_case(case_id, "DISMISSED", 0, "another-analyst", None)
    with psycopg.connect(dsn) as connection:
        assert connection.execute(
            "SELECT actor_id, previous_status, new_status FROM case_audit WHERE case_id = %s",
            (case_id,),
        ).fetchall() == [("test-analyst", "OPEN", "IN_REVIEW")]
