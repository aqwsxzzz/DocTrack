import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from ..client.models import AccessLevel

InviteStatus = Literal["pending", "used", "expired", "revoked"]


class InviteGrantIn(BaseModel):
    client_id: uuid.UUID
    access_level: AccessLevel


class InviteCreate(BaseModel):
    email: EmailStr | None = None
    label: str | None = Field(default=None, max_length=255)
    expires_in_days: int = Field(default=7, ge=1, le=30)
    grants: list[InviteGrantIn] = Field(default_factory=list, max_length=200)

    @field_validator("grants")
    @classmethod
    def _unique_clients(cls, grants: list[InviteGrantIn]) -> list[InviteGrantIn]:
        ids = [g.client_id for g in grants]
        if len(ids) != len(set(ids)):
            raise ValueError("Each client can appear only once")
        return grants

    @field_validator("label")
    @classmethod
    def _blank_label_is_none(cls, label: str | None) -> str | None:
        return label.strip() or None if label else None


class InviteGrantOut(BaseModel):
    client_id: uuid.UUID
    client_name: str
    access_level: AccessLevel


class InviteOut(BaseModel):
    id: uuid.UUID
    email: str | None
    label: str | None
    created_at: datetime
    expires_at: datetime
    used_at: datetime | None
    used_by_name: str | None
    revoked_at: datetime | None
    status: InviteStatus
    grants: list[InviteGrantOut]


class InviteListResponse(BaseModel):
    items: list[InviteOut]
    total: int


class InviteCreated(BaseModel):
    """Returned once at creation — the only time the raw token is visible."""

    invite: InviteOut
    token: str


class InvitePreview(BaseModel):
    """Public view of a usable invite, for prefilling the sign-up form."""

    email: str | None
    expires_at: datetime
