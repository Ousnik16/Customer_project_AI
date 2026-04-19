from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DATASET = REPO_ROOT / "backend" / "data" / "Reviews_dataset.csv"
DAY9_DATASET = REPO_ROOT / "Day 9" / "archive (2)" / "Reviews_dataset.csv"
POLICIES_DATASET = REPO_ROOT / "backend" / "data" / "policies.json"


class Settings(BaseSettings):
    app_name: str = "E-Commerce Product Review Intelligence System"
    app_version: str = "1.0.0"
    dataset_path: Path = BACKEND_DATASET if BACKEND_DATASET.exists() else DAY9_DATASET
    product_grouping_strategy: str = "normalized_name"
    keyword_count: int = 8
    keyword_method: str = "frequency"
    overall_sentiment_threshold: float = 0.5
    sentiment_positive_threshold: float = 0.2
    sentiment_negative_threshold: float = -0.2
    api_prefix: str = ""
    policy_dataset_path: Path = POLICIES_DATASET
    bm25_low_score_threshold: float = 0.6
    api_key: str = ""
    model: str = "sarvam-105b"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ]

    model_config = SettingsConfigDict(env_file=".env", env_prefix="SARVAM_")


@lru_cache
def get_settings() -> Settings:
    return Settings()
