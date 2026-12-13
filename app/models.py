"""ORM model for five-factor assignee ranking weight configuration."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utcnow() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


class SaiAssignWeight(Base):
    """Weight configuration table for the five-factor lead assignment ranker."""

    __tablename__ = "sai_assign_weight"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    site_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    specialty_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.35)
    load_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.25)
    conversion_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.20)
    rotation_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.10)
    history_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.10)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
