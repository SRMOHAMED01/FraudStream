from dataclasses import dataclass
import uuid, datetime
@dataclass
class Transaction:
    transaction_id: str
    account_id: str
    merchant_id: str
    event_time: str
    produced_at: str
    amount_minor: int
    currency: str = "MAD"
    country: str = "MA"
    channel: str = "WEB"
    device_id: str = ""
    def to_payload(self):
        return {k: getattr(self,k) for k in self.__dataclass_fields__}
@dataclass
class ScenarioRecord:
    transaction: Transaction
    is_fraud: bool
    scenario: str
