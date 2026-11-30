"""Batch id → display-name lookups used when building vault responses."""

import uuid
from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import User
from ..client.models import Client


async def user_names(db: AsyncSession, ids: Iterable[uuid.UUID | None]) -> dict[uuid.UUID, str]:
    id_list = [i for i in set(ids) if i is not None]
    if not id_list:
        return {}
    rows = await db.execute(select(User.id, User.full_name).where(User.id.in_(id_list)))
    return {row.id: row.full_name for row in rows.all()}


async def client_names(
    db: AsyncSession, ids: Iterable[uuid.UUID | None]
) -> dict[uuid.UUID, str]:
    id_list = [i for i in set(ids) if i is not None]
    if not id_list:
        return {}
    rows = await db.execute(select(Client.id, Client.name).where(Client.id.in_(id_list)))
    return {row.id: row.name for row in rows.all()}


def person_display(
    names: dict[uuid.UUID, str], user_id: uuid.UUID | None, label: str | None
) -> str | None:
    """An app user's name, else the typed label."""
    return names.get(user_id) if user_id else label
