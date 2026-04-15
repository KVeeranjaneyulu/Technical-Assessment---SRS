from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    review_queue_db_path: str = "review_queue.db"
    anomaly_z_threshold: float = 2.5
    low_confidence_threshold: float = 0.7
    minimum_history_for_detection: int = 5

    model_config = SettingsConfigDict(env_prefix="GUARDRAIL_")


settings = Settings()
