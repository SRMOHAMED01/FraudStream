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

    def list_decisions(self, action, cursor, limit, query_prefix):
        assert (action, cursor, limit) == ("FLAG", "previous", 1)
        assert query_prefix == "acct"
        return [{"decision_id": "decision"}], "decision"

    def get_decision(self, decision_id):
        return None

    def transition_case(self, case_id, status, expected_version, actor, reason):
        assert (case_id, status, actor, reason) == (UUID(CASE), "IN_REVIEW", "demo-analyst", "transaction review")
        if expected_version != 0:
            raise CaseConflict("Case version changed")
        return {"case_id": case_id, "status": status, "row_version": 1}

    def profile(self, actor, default):
        assert actor == "demo-analyst"
        return getattr(self, "saved_profile", default)

    def save_profile(self, actor, profile):
        assert actor == "demo-analyst"
        self.saved_profile = profile
        return profile

    def trace(self, transaction_id):
        if transaction_id == UUID(CASE):
            return {"decisions": [], "cases": [], "receipts": [{"outcome": "late"}]}
        return {"decisions": [], "cases": [], "receipts": []}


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
    result = api.get("/v1/decisions", params={"action": "FLAG", "cursor": "previous", "limit": 1, "q": " acct "}, headers=AUTH)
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


def test_history_serves_the_latest_completed_manifest(tmp_path):
    api = TestClient(create_app(Settings(demo_token="example-test-token", history_root=str(tmp_path)), TestRepository()))
    assert api.get("/v1/reports/history").status_code == 401
    assert api.get("/v1/reports/history", headers=AUTH).json()["published_at"] is None

    (tmp_path / "latest.json").write_text(
        '{"published_at":"2026-12-30T20:00:00+00:00","decisions":1,"evidence_records":3,"hourly":[]}',
        encoding="utf-8",
    )
    assert api.get("/v1/reports/history", headers=AUTH).json()["decisions"] == 1


def test_analyst_preferences_are_validated_and_saved():
    api = client()
    assert api.get("/v1/me").status_code == 401
    assert api.get("/v1/me", headers=AUTH).json()["start_page"] == "Home"
    data = {"display_name": " Atlas ", "timezone": "Africa/Casablanca", "start_page": "Review queue"}
    assert api.put("/v1/me", headers=AUTH, json={**data, "display_name": "   "}).status_code == 422
    assert api.put("/v1/me", headers=AUTH, json={**data, "timezone": "Nowhere"}).status_code == 422
    assert api.put("/v1/me", headers=AUTH, json=data).json()["display_name"] == "Atlas"
    assert api.get("/v1/me", headers=AUTH).json()["timezone"] == "Africa/Casablanca"


def test_tools_explain_scenarios_and_trace_rejections():
    api = client()
    inputs = {"amount_minor": 12000, "prior_payments": 3, "new_device": True, "country_change": True}
    assert api.post("/v1/tools/simulate", json=inputs).status_code == 401
    result = api.post("/v1/tools/simulate", headers=AUTH, json=inputs).json()
    assert (result["risk_score"], result["action"]) == (65, "REVIEW")
    assert [signal["points"] for signal in result["signals"]] == [30, 20, 15]
    assert api.get(f"/v1/tools/trace/{CASE}", headers=AUTH).json()["receipts"][0]["outcome"] == "late"
    assert api.get("/v1/tools/trace/00000000-0000-0000-0000-000000000001", headers=AUTH).status_code == 404
