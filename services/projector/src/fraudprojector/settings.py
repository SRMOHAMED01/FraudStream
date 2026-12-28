from pydantic_settings import BaseSettings
class ProjectorSettings(BaseSettings):
    group_id: str = "fraud-projector"
    topic: str = "transactions.scored.v1"
    dsn: str = "postgresql://fraud:fraud@localhost:5432/fraudstream"
    class Config:
        env_prefix = "PROJ_"
