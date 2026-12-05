"""Configuration management for OmniRetail-FDE backend."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_DB = BACKEND_DIR / "omniretail_fde.db"


@dataclass(frozen=True)
class Settings:
    app_name: str
    database_url: str
    jwt_secret: str
    jwt_algorithm: str
    jwt_expire_minutes: int
    default_tenant: str


def get_settings() -> Settings:
    db_url = os.environ.get("OMNIRETAIL_DATABASE_URL") or f"sqlite:///{DEFAULT_DB}"
    return Settings(
        app_name="OmniRetail-FDE · 全渠道零售智能导购与售后风控平台",
        database_url=db_url,
        jwt_secret=os.environ.get("OMNIRETAIL_JWT_SECRET", "omniretail-fde-stage2-jwt-secret-2026"),
        jwt_algorithm="HS256",
        jwt_expire_minutes=int(os.environ.get("OMNIRETAIL_JWT_EXPIRE_MINUTES", "720")),
        default_tenant=os.environ.get("OMNIRETAIL_DEFAULT_TENANT", "omni-mall-prod"),
    )
