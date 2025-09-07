from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path

class Settings(BaseSettings):
    MODEL_BACKEND: str = Field(default="lightgbm", description="{lightgbm|xgboost}")
    MODEL_PATH: str = "app/data/models/model_lgbm.bin"
    MODEL_VERSION: str = "v0.1.0"
    PROMPT_PATH: str = "app/data/prompts/llm_triage_prompt.txt"
    LLM_BASE_URL: str = "http://localhost:11434/v1/chat/completions"
    LLM_API_KEY: str = "DEV_KEY"
    DB_URL: str = "sqlite+aiosqlite:///./triage.db"
    ENABLE_PHI_PERSISTENCE: bool = False
    REGEX_BLOCK_DOSES: bool = True

    class Config:
        env_file = ".env"

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
