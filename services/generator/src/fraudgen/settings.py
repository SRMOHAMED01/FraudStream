from pydantic_settings import BaseSettings
class GeneratorSettings(BaseSettings):
    seed: int = 42
    rate: float = 10.0
    count: int = 100
    brokers: str = "localhost:9092"
    raw_topic: str = "transactions.raw.v1"
    labels_topic: str = "transactions.labels.v1"
    class Config:
        env_prefix = "GEN_"
