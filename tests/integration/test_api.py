from uuid import UUID

import psycopg
from fastapi.testclient import TestClient

from fraud_api.main import create_app
from fraud_api.repository import CaseConflict
from fraud_api.settings import Settings

CASE = "00000000-0000-0000-0000-000000000042"
AUTH = {"Authorization": "Bearer example-test-token"}


class TestRepository:
    __test__ = False

    def ready(self):
        raise psycopg.OperationalError("test connection failure")

    def list_decisions(self, action, cursor, limit):
        assert (action, cursor, limit) == ("FLAG", "previous", 1)
        return [{"decision_id": "decision"}], "decision"

    def get_decision(self, decision_id):
        return None

    def transition_case(self, case_id, status, expected_version, actor, reason):
        assert (case_id, status, actor, reason) == (UUID(CASE), "IN_REVIEW", "demo-analyst", "transaction review")
        if expected_version != 0:
            raise CaseConflict("Case version changed")
        return {"case_id": case_id, "status": status, "row_version": 1}


def client():
    return TestClient(create_app(Settings(demo_token="example-test-token"), TestRepository()))


def test_demo_auth_and_pagination():
    api = client()
    assert api.get("/health/live").status_code == 200
    assert api.get("/health/ready").status_code == 503
    assert api.get("/v1/decisions").status_code == 401
    assert api.get("/v1/reports/reconciliation").status_code == 401
    assert api.get("/v1/reports/evaluation?as_of=2026-01-01T00:00:00", headers=AUTH).status_code == 422
    assert api.get("/v1/decisions", headers={"Authorization": "Bearer wrong"}).status_code == 401
    result = api.get("/v1/decisions?action=FLAG&cursor=previous&limit=1", headers=AUTH)
    assert result.json() == {"items": [{"decision_id": "decision"}], "next_cursor": "decision"}
    assert api.get("/v1/decisions?action=bad", headers=AUTH).status_code == 422
    assert api.get("/v1/decisions/missing", headers=AUTH).status_code == 404


def test_case_update_validates_request_and_returns_conflicts():
    api = client()
    data = {"status": "IN_REVIEW", "reason": "transaction review"}
    route = f"/v1/cases/{CASE}"
    assert api.patch(route, headers=AUTH, json={**data, "expected_version": -1}).status_code == 422
    assert api.patch(route, headers=AUTH, json={**data, "expected_version": 1}).status_code == 409
    assert api.patch(route, headers=AUTH, json={**data, "expected_version": 0}).json()["row_version"] == 1
