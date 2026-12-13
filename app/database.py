"""Database configuration and SQLAlchemy session factory."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


def get_database_url() -> str:
    """Return PostgreSQL connection URL from environment."""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL environment variable is required")
    return url


class Base(DeclarativeBase):
    """Declarative base for ORM models."""


def get_session_factory(database_url: str | None = None) -> sessionmaker[Session]:
    """Create SQLAlchemy sessionmaker for the configured database URL."""
    engine = create_engine(database_url or get_database_url(), future=True, pool_pre_ping=True)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
