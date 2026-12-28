from pydantic import BaseModel
class DecisionView(BaseModel):
    decision_id: str
    transaction_id: str
    risk_score: int
    action: str
