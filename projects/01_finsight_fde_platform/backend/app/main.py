"""FinSight-FDE FastAPI Application Entry Point."""

from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, evals, knowledge, ops, research, risk
from app.core.config import get_settings
from app.db.database import get_session_factory, init_db
from app.db.seed_data import seed_initial_documents


def bootstrap_database() -> None:
    init_db()
    factory = get_session_factory()
    with factory() as db:
        seed_initial_documents(db)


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
    def health() -> dict[str, str]:
        cfg = get_settings()
        return {
            "status": "ok",
            "service": "finsight-fde-backend",
            "llm_mode": cfg.llm_mode,
        }

    application.include_router(auth.router)
    application.include_router(research.router)
    application.include_router(risk.router)
    application.include_router(knowledge.router)
    application.include_router(evals.router)
    application.include_router(ops.router)
    return application


app = create_app()
