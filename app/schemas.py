from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class StandardResponse(BaseModel):
    status: Literal["ok", "error"]
    summary: str
    logs: list[str] | None = None
    leads: list[dict] | None = None
    messages_sent: int | None = None
    next_steps: list[str] | None = None
    report: dict | None = None


class CampaignCreate(BaseModel):
    name: str
    goal: Optional[str] = None
    audience: Optional[str] = None
    message_template: str
    llm_prompt: Optional[str] = None
    source_metadata: Optional[dict[str, Any]] = None
    require_consent: bool = True
    test_mode: bool = False
    rate_limit: Optional[str] = None


class CampaignOut(BaseModel):
    id: int
    name: str
    status: str

    class Config:
        from_attributes = True


class LeadCreate(BaseModel):
    name: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    location: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    whatsapp_number: Optional[str] = None
    has_consent: bool = False
    consent_source: Optional[str] = None
    consent_timestamp: Optional[datetime] = None


class LeadOut(BaseModel):
    id: int
    name: Optional[str]
    company: Optional[str]
    title: Optional[str]
    location: Optional[str]
    whatsapp_number: Optional[str]
    has_consent: bool
    unsubscribed: bool

    class Config:
        from_attributes = True


class GenerateRequest(BaseModel):
    criteria: dict[str, Any] = Field(default_factory=dict)
    limit: int = 25
    campaign_id: Optional[int] = None


class PersonalizeRequest(BaseModel):
    campaign_id: int
    lead_ids: Optional[list[int]] = None
    use_llm: bool = True


class SendRequest(BaseModel):
    campaign_id: int
    limit: Optional[int] = None
    sync: bool = False


class AnalyticsQuery(BaseModel):
    campaign_id: int
    format: Literal["json", "csv"] = "json"
