from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class GeneratorSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GEN_", extra="ignore")

    seed: int = 42
    scenario_set: Literal["profiles", "legacy"] = "profiles"
    count: int = Field(default=100, ge=0)
    brokers: str = "127.0.0.1:29092"
    raw_topic: str = "fraud.transactions.raw.v1"
    labels_topic: str = "fraud.labels.v1"
    start_time: str = "2026-01-01T00:00:00Z"
    duplicate_rate: float = 0.0
    malformed_rate: float = 0.0
    late_rate: float = 0.0

    @field_validator("duplicate_rate", "malformed_rate", "late_rate")
    @classmethod
    def valid_rate(cls, value: float) -> float:
        if not 0 <= value <= 1:
            raise ValueError("fault rates must be between 0 and 1")
        return value
