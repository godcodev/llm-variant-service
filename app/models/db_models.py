from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    ForeignKey,
    Text,
    Index,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.core.db import Base


class RequestModel(Base):
    __tablename__ = "requests"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    context: Mapped[str | None] = mapped_column(Text, nullable=True)
    tone: Mapped[str] = mapped_column(String(64), nullable=False)
    num_variants: Mapped[int] = mapped_column(Integer, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, index=True
    )
    generated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    summary_total: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    summary_passed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    summary_failed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    variants: Mapped[list[VariantModel]] = relationship(
        "VariantModel",
        back_populates="request",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    __table_args__ = (
        Index(
            "ix_requests_topic_created_at",
            "topic",
            "created_at",
        ),
    )


class VariantModel(Base):
    __tablename__ = "variants"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    request_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("requests.id"),
        nullable=False,
        index=True,
    )

    text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_llm_output: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, index=True
    )

    request: Mapped[RequestModel] = relationship(
        "RequestModel",
        back_populates="variants",
    )

    __table_args__ = (
        Index(
            "ix_variants_request_status",
            "request_id",
            "status",
        ),
    )
