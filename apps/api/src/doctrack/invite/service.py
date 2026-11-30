import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import User
from ..client.models import Client
from .models import Invite, InviteGrant
from .schemas import InviteCreate, InviteGrantOut, InviteOut, InviteStatus


class UnknownClientError(Exception):
    """A grant references a client that does not exist."""


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def invite_status(invite: Invite, now: datetime) -> InviteStatus:
    if invite.revoked_at is not None:
        return "revoked"
    if invite.used_at is not None:
        return "used"
    if invite.expires_at <= now:
        return "expired"
    return "pending"


async def create_invite(
    db: AsyncSession, data: InviteCreate, created_by: uuid.UUID
) -> tuple[Invite, str]:
    """Persist a new invite; returns it with the raw token (never stored)."""
    client_ids = {g.client_id for g in data.grants}
    if client_ids:
        found = await db.scalar(
            select(func.count()).select_from(Client).where(Client.id.in_(client_ids))
        )
        if found != len(client_ids):
            raise UnknownClientError
    token = secrets.token_urlsafe(32)
    invite = Invite(
        token_hash=hash_token(token),
        email=data.email,
        label=data.label,
        created_by=created_by,
        expires_at=datetime.now(UTC) + timedelta(days=data.expires_in_days),
        grants=[
            InviteGrant(client_id=g.client_id, access_level=g.access_level) for g in data.grants
        ],
    )
    db.add(invite)
    await db.commit()
    await db.refresh(invite)
    return invite, token


async def find_usable_invite(
    db: AsyncSession, token: str, *, for_update: bool = False
) -> Invite | None:
    """The pending invite behind `token`, or None if unknown/used/expired/revoked."""
    query = select(Invite).where(Invite.token_hash == hash_token(token))
    if for_update:
        query = query.with_for_update()
    invite = await db.scalar(query)
    if invite is None or invite_status(invite, datetime.now(UTC)) != "pending":
        return None
    return invite


async def list_invites(
    db: AsyncSession, *, limit: int, offset: int
) -> tuple[list[Invite], int]:
    total = await db.scalar(select(func.count()).select_from(Invite)) or 0
    result = await db.scalars(
        select(Invite).order_by(Invite.created_at.desc()).limit(limit).offset(offset)
    )
    return list(result.all()), total


async def revoke_invite(db: AsyncSession, invite: Invite) -> bool:
    """Revoke a not-yet-used invite. False when it was already used."""
    if invite.used_at is not None:
        return False
    if invite.revoked_at is None:
        invite.revoked_at = datetime.now(UTC)
        await db.commit()
    return True


async def build_invite_outs(db: AsyncSession, invites: list[Invite]) -> list[InviteOut]:
    """Resolve client and user names in two queries for the whole page."""
    client_ids = {g.client_id for i in invites for g in i.grants}
    user_ids = {i.used_by for i in invites if i.used_by is not None}
    clients = await db.execute(select(Client.id, Client.name).where(Client.id.in_(client_ids)))
    users = await db.execute(select(User.id, User.full_name).where(User.id.in_(user_ids)))
    client_names: dict[uuid.UUID, str] = {row.id: row.name for row in clients}
    user_names: dict[uuid.UUID, str] = {row.id: row.full_name for row in users}
    now = datetime.now(UTC)
    return [_invite_out(i, now, client_names, user_names) for i in invites]


def _invite_out(
    invite: Invite,
    now: datetime,
    client_names: dict[uuid.UUID, str],
    user_names: dict[uuid.UUID, str],
) -> InviteOut:
    grants = [
        InviteGrantOut(
            client_id=g.client_id,
            client_name=client_names.get(g.client_id, ""),
            access_level=g.access_level,
        )
        for g in invite.grants
    ]
    return InviteOut(
        id=invite.id,
        email=invite.email,
        label=invite.label,
        created_at=invite.created_at,
        expires_at=invite.expires_at,
        used_at=invite.used_at,
        used_by_name=user_names.get(invite.used_by) if invite.used_by else None,
        revoked_at=invite.revoked_at,
        status=invite_status(invite, now),
        grants=sorted(grants, key=lambda g: g.client_name.lower()),
    )
