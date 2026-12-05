"""Database engine & session factory with dynamic URL reloading for isolated tests."""

from __future__ import annotations

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from omni_app.core.config import get_settings
from omni_app.db.models import Base


_ENGINE: Engine | None = None
_ENGINE_URL: str | None = None
_SESSION_FACTORY: sessionmaker | None = None


def get_engine() -> Engine:
    global _ENGINE, _ENGINE_URL, _SESSION_FACTORY
    url = get_settings().database_url
    if _ENGINE is None or _ENGINE_URL != url:
        connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
        _ENGINE = create_engine(url, connect_args=connect_args, future=True)
        _ENGINE_URL = url
        _SESSION_FACTORY = sessionmaker(autocommit=False, autoflush=False, bind=_ENGINE)
    return _ENGINE


def get_session_factory() -> sessionmaker:
    get_engine()
    assert _SESSION_FACTORY is not None
    return _SESSION_FACTORY


def init_db() -> None:
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    factory = get_session_factory()
    db = factory()
    try:
        yield db
    finally:
        db.close()
