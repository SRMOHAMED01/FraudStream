from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    dsn: str = "postgresql://fraud:fraud@localhost:5432/fraudstream"
    class Config:
        env_prefix = "API_"
