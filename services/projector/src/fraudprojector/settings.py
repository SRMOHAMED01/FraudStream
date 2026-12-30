from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProjectorSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="PROJECTOR_", extra="ignore")

    brokers: str = "localhost:29092"
    group_id: str = "fraudstream-projector-v1"
    topic: str = "fraud.transactions.scored.v1"
    dsn: str = "postgresql://fraud:fraud@localhost:5432/fraudstream"
    poll_timeout_ms: int = Field(default=1000, gt=0)
