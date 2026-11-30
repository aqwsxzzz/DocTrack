import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import AccessLevel, Client


class ClientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=10_000)


class ClientUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=10_000)


class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    notes: str | None
    created_at: datetime


class ClientAccessOut(ClientOut):
    """A client as seen by the caller, with the caller's level on it."""

    access_level: AccessLevel

    @classmethod
    def from_client(cls, client: Client, level: AccessLevel) -> ClientAccessOut:
        return cls(
            id=client.id,
            name=client.name,
            notes=client.notes,
            created_at=client.created_at,
            access_level=level,
        )


class ClientListResponse(BaseModel):
    items: list[ClientAccessOut]
    total: int


class MemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    access_level: AccessLevel
    granted_at: datetime


class AddMemberRequest(BaseModel):
    user_id: uuid.UUID
    access_level: AccessLevel = AccessLevel.read


class UpdateMemberRequest(BaseModel):
    access_level: AccessLevel
