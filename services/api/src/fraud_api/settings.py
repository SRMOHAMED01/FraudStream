from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="API_")

    dsn: str = "postgresql://fraud:fraud@localhost:5432/fraudstream"
    demo_token: str = "fraudstream-local-demo"
