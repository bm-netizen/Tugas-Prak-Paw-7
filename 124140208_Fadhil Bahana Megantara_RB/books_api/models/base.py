from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer

from .meta import Base


def utcnow():
    """Waktu sekarang dalam UTC (timezone-aware)."""
    return datetime.now(timezone.utc)


class BaseModel(Base):
    """Model abstrak: kolom umum untuk semua tabel."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False,
                        default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False,
                        default=utcnow, onupdate=utcnow)
