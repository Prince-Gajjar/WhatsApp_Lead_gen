from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from .database import Base


class CampaignStatus(str, Enum):
    draft = "draft"
    running = "running"
    paused = "paused"
    completed = "completed"
    failed = "failed"


class MessageStatus(str, Enum):
    pending = "pending"
    queued = "queued"
    sent = "sent"
    delivered = "delivered"
    failed = "failed"
    replied = "replied"
    blocked = "blocked"
    no_consent = "no_consent"
    unsubscribed = "unsubscribed"


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class Campaign(Base, TimestampMixin):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    goal: Mapped[Optional[str]] = mapped_column(String(500))
    audience: Mapped[Optional[str]] = mapped_column(String(500))

    message_template: Mapped[str] = mapped_column(Text, nullable=False)
    llm_prompt: Mapped[Optional[str]] = mapped_column(Text)

    source_metadata: Mapped[Optional[str]] = mapped_column(Text)  # JSON-encoded

    status: Mapped[CampaignStatus] = mapped_column(SAEnum(CampaignStatus), default=CampaignStatus.draft, nullable=False)

    require_consent: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    test_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rate_limit: Mapped[Optional[str]] = mapped_column(String(50))

    leads: Mapped[list[CampaignLead]] = relationship("CampaignLead", back_populates="campaign", cascade="all, delete-orphan")


class Lead(Base, TimestampMixin):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(String(200))
    company: Mapped[Optional[str]] = mapped_column(String(200))
    title: Mapped[Optional[str]] = mapped_column(String(200))
    location: Mapped[Optional[str]] = mapped_column(String(200))

    email: Mapped[Optional[str]] = mapped_column(String(320))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    whatsapp_number: Mapped[Optional[str]] = mapped_column(String(50), index=True)

    hashed_email: Mapped[Optional[str]] = mapped_column(String(128), index=True)
    hashed_phone: Mapped[Optional[str]] = mapped_column(String(128), index=True)

    has_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_source: Mapped[Optional[str]] = mapped_column(String(200))
    consent_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime)

    unsubscribed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    campaigns: Mapped[list[CampaignLead]] = relationship("CampaignLead", back_populates="lead", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_leads_email_phone", "hashed_email", "hashed_phone"),
    )


class CampaignLead(Base, TimestampMixin):
    __tablename__ = "campaign_leads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)

    personalized_message: Mapped[Optional[str]] = mapped_column(Text)
    message_sid: Mapped[Optional[str]] = mapped_column(String(100), index=True)

    status: Mapped[MessageStatus] = mapped_column(SAEnum(MessageStatus), default=MessageStatus.pending, nullable=False)

    queued_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    replied_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    send_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_error: Mapped[Optional[str]] = mapped_column(Text)

    campaign: Mapped[Campaign] = relationship("Campaign", back_populates="leads")
    lead: Mapped[Lead] = relationship("Lead", back_populates="campaigns")

    __table_args__ = (
        UniqueConstraint("campaign_id", "lead_id", name="uq_campaign_lead"),
        CheckConstraint("send_attempts >= 0", name="ck_send_attempts_positive"),
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    action: Mapped[str] = mapped_column(String(200), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[Optional[int]] = mapped_column(Integer)
    details: Mapped[Optional[str]] = mapped_column(Text)  # JSON-encoded, anonymized where possible
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
