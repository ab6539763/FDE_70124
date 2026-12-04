"""FinSight-FDE configuration supporting demo and live LLM modes."""

from __future__ import annotations

import os
from pathlib import Path
from pydantic_settings import BaseSettings


BACKEND_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    app_name: str = "FinSight-FDE 企业级金融风控与投研智能中枢"
    llm_mode: str = os.getenv("LLM_MODE", "demo")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    jwt_secret: str = os.getenv("JWT_SECRET", "finsight-fde-enterprise-dev-secret-2026")
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480
    database_url: str = os.getenv(
        "DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'finsight_runtime.db').resolve()}"
    )


def get_settings() -> Settings:
    return Settings(
        llm_mode=os.getenv("LLM_MODE", "demo"),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        jwt_secret=os.getenv("JWT_SECRET", "finsight-fde-enterprise-dev-secret-2026"),
        database_url=os.getenv(
            "DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'finsight_runtime.db').resolve()}"
        ),
    )
