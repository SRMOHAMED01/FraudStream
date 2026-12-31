import json
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, StringConstraints

from .security import current_principal

router = APIRouter(prefix="/v1", dependencies=[Depends(current_principal)])
Timezone = Literal["UTC", "Africa/Casablanca", "Europe/Paris", "America/New_York"]
StartPage = Literal["Home", "Payment monitor", "Review queue", "Rule evaluation", "History", "Tools"]
DisplayName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


class Profile(BaseModel):
    display_name: DisplayName = "Demo analyst"
    timezone: Timezone = "UTC"
    start_page: StartPage = "Home"


class Scenario(BaseModel):
    amount_minor: int = Field(ge=1, le=1_000_000_000)
    prior_payments: int = Field(ge=0, le=10000)
    new_device: bool = False
    country_change: bool = False


def simulate(scenario: Scenario, policy: dict) -> dict:
    signals = [
        ("DEMO_HIGH_AMOUNT", scenario.amount_minor >= 50_000),
        ("DEMO_VELOCITY", scenario.prior_payments >= 3),
        ("DEMO_COUNTRY_CHANGE", scenario.country_change),
        ("DEMO_NEW_DEVICE", scenario.new_device),
    ]
    reasons = [{"code": name, "points": policy["weights"][name]} for name, active in signals if active]
    score = min(sum(reason["points"] for reason in reasons), 100)
    thresholds = policy["decision"]
    if score >= thresholds["flag_min"]:
        action = "FLAG"
    elif score >= thresholds["review_min"]:
        action = "REVIEW"
    else:
        action = "ALLOW"
    return {"risk_score": score, "action": action, "signals": reasons,
            "rules_version": policy["version"], "thresholds": thresholds}


@router.get("/me")
def profile(request: Request, actor: str = Depends(current_principal)):
    repository = request.app.state.repository
    return {"actor_id": actor, **repository.profile(actor, Profile().model_dump())}


@router.put("/me")
def update_profile(profile: Profile, request: Request, actor: str = Depends(current_principal)):
    saved = request.app.state.repository.save_profile(actor, profile.model_dump())
    return {"actor_id": actor, **saved}


@router.post("/tools/simulate")
def score_scenario(scenario: Scenario, request: Request):
    path = Path(request.app.state.settings.rules_file)
    try:
        policy = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise HTTPException(503, "Rule configuration is unavailable") from error
    return simulate(scenario, policy)


@router.get("/tools/trace/{transaction_id}")
def trace(transaction_id: UUID, request: Request):
    result = request.app.state.repository.trace(transaction_id)
    if not any(result.values()):
        raise HTTPException(404, "No payment evidence was found for this transaction")
    return result
