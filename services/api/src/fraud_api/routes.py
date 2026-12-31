from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from .repository import CaseConflict, MissingCase
from .security import current_principal

router = APIRouter(prefix="/v1", dependencies=[Depends(current_principal)])
Action = Literal["ALLOW", "REVIEW", "FLAG"]
CaseStatus = Literal["OPEN", "IN_REVIEW", "RESOLVED", "DISMISSED"]


class CaseUpdate(BaseModel):
    status: CaseStatus
    expected_version: int = Field(ge=0)
    reason: str | None = Field(default=None, max_length=500)


@router.get("/decisions")
def list_decisions(
    request: Request, action: Action | None = None, cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    q: str | None = Query(default=None, max_length=100, description="Account or transaction ID prefix"),
):
    items, next_cursor = request.app.state.repository.list_decisions(action, cursor, limit, q.strip() if q else None)
    return {"items": items, "next_cursor": next_cursor}


@router.get("/decisions/{decision_id}")
def get_decision(request: Request, decision_id: str):
    result = request.app.state.repository.get_decision(decision_id)
    if result is None:
        raise HTTPException(404, "Decision not found")
    return result


@router.get("/cases")
def list_cases(
    request: Request, status: CaseStatus | None = None, cursor: UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    q: str | None = Query(default=None, max_length=100, description="Account or case ID prefix"),
):
    items, next_cursor = request.app.state.repository.list_cases(status, cursor, limit, q.strip() if q else None)
    return {"items": items, "next_cursor": next_cursor}


@router.patch("/cases/{case_id}")
def update_case(request: Request, case_id: UUID, update: CaseUpdate, actor: str = Depends(current_principal)):
    try:
        return request.app.state.repository.transition_case(
            case_id, update.status, update.expected_version, actor, update.reason,
        )
    except MissingCase as error:
        raise HTTPException(404, "Case not found") from error
    except CaseConflict as error:
        raise HTTPException(409, str(error)) from error


@router.get("/cases/{case_id}/audit")
def case_audit(request: Request, case_id: UUID):
    return {"items": request.app.state.repository.case_audit(case_id)}
