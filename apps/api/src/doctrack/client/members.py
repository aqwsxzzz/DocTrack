"""Member wiring for a client — the UserClient rows that grant access."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import User
from .models import AccessLevel, UserClient
from .schemas import MemberOut


async def list_members(db: AsyncSession, client_id: uuid.UUID) -> list[MemberOut]:
    result = await db.execute(
        select(
            User.id, User.email, User.full_name, UserClient.access_level, UserClient.granted_at
        )
        .join(UserClient, UserClient.user_id == User.id)
        .where(UserClient.client_id == client_id)
        .order_by(User.full_name)
    )
    return [
        MemberOut(
            id=row.id,
            email=row.email,
            full_name=row.full_name,
            access_level=row.access_level,
            granted_at=row.granted_at,
        )
        for row in result.all()
    ]


async def add_member(db: AsyncSession, link: UserClient) -> bool:
    if await db.get(UserClient, (link.user_id, link.client_id)) is not None:
        return False
    db.add(link)
    await db.commit()
    return True


async def set_member_level(
    db: AsyncSession, client_id: uuid.UUID, user_id: uuid.UUID, level: AccessLevel
) -> bool:
    link = await db.get(UserClient, (user_id, client_id))
    if link is None:
        return False
    link.access_level = level
    await db.commit()
    return True


async def remove_member(db: AsyncSession, client_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    link = await db.get(UserClient, (user_id, client_id))
    if link is None:
        return False
    await db.delete(link)
    await db.commit()
    return True
