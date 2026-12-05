"""OmniRetail-FDE FastAPI Application Entry Point."""

from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from omni_app.api import aftersale, auth, chat, dsl, evals, ops
from omni_app.core.config import get_settings
from omni_app.core.telemetry import TELEMETRY
from omni_app.db.database import get_session_factory, init_db
from omni_app.db.seed_data import seed_initial_retail_data


def bootstrap_database() -> None:
    init_db()
    factory = get_session_factory()
    with factory() as db:
        seed_initial_retail_data(db)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    bootstrap_database()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/health")
    def health() -> dict[str, object]:
        return {
            "status": "ok",
            "service": "omniretail-fde-backend",
            "fallback_mode": TELEMETRY.is_force_fallback(),
        }

    application.include_router(auth.router)
    application.include_router(chat.router)
    application.include_router(aftersale.router)
    application.include_router(dsl.router)
    application.include_router(evals.router)
    application.include_router(ops.router)
    return application


app = create_app()
