from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

router = APIRouter(prefix="/v1")


class CaseUpdate(BaseModel):
    status: str = Field(pattern="^(OPEN|IN_REVIEW|RESOLVED|DISMISSED)$")
    expected_version: int = Field(ge=0)
    reason: str | None = Field(default=None, max_length=500)


@router.get("/decisions")
def list_decisions(
    action: str | None = Query(default=None, pattern="^(ALLOW|REVIEW|FLAG)?$"),
    cursor: str | None = None,
):
    return {"items": [], "next_cursor": None, "filters": {"action": action, "cursor": cursor}}


@router.get("/decisions/{decision_id}")
def get_decision(decision_id: str):
    raise HTTPException(status_code=404, detail="Decision not found")


@router.get("/cases")
def list_cases(status: str | None = Query(default=None, pattern="^(OPEN|IN_REVIEW|RESOLVED|DISMISSED)?$")):
    return {"items": [], "next_cursor": None, "status": status}


@router.patch("/cases/{case_id}")
def update_case(case_id: str, update: CaseUpdate):
    return {"case_id": case_id, "status": update.status, "row_version": update.expected_version + 1}
