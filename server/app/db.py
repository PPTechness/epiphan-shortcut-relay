from __future__ import annotations

from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .config import Settings
from .models import Base


def _sqlite_path_from_url(database_url: str) -> Path | None:
    if database_url.startswith("sqlite:///"):
        raw_path = database_url.removeprefix("sqlite:///")
        if raw_path and raw_path != ":memory:":
            return Path(raw_path)
    if database_url.startswith("sqlite:////"):
        raw_path = "/" + database_url.removeprefix("sqlite:////")
        return Path(raw_path)
    return None


def ensure_database_parent(database_url: str) -> None:
    db_path = _sqlite_path_from_url(database_url)
    if db_path is not None:
        db_path.parent.mkdir(parents=True, exist_ok=True)


def make_engine(settings: Settings) -> Engine:
    ensure_database_parent(settings.database_url)
    connect_args = {}
    if settings.database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(settings.database_url, connect_args=connect_args)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def initialise_database(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)


def session_scope(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
