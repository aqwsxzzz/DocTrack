import uuid

from sqlalchemy import Select, func, literal, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import Role, User
from .models import AccessLevel, Client, UserClient
from .schemas import ClientAccessOut, ClientCreate, ClientUpdate


async def create_client(db: AsyncSession, data: ClientCreate) -> Client:
    client = Client(name=data.name, notes=data.notes)
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return client


async def get_client(db: AsyncSession, client_id: uuid.UUID) -> Client | None:
    return await db.get(Client, client_id)


def _visible_clients_query(
    user: User, need: AccessLevel
) -> Select[tuple[Client, AccessLevel]]:
    if user.role is Role.admin:
        return select(Client, literal(AccessLevel.edit.value).label("access_level"))
    query = (
        select(Client, UserClient.access_level)
        .join(UserClient, UserClient.client_id == Client.id)
        .where(UserClient.user_id == user.id)
    )
    if need is AccessLevel.edit:
        query = query.where(UserClient.access_level == AccessLevel.edit)
    return query


def visible_client_ids_query(
    user: User, need: AccessLevel = AccessLevel.read
) -> Select[tuple[uuid.UUID]]:
    """Client ids the user may see (or edit) — all for admins, wired-only for members."""
    query = select(Client.id)
    if user.role is Role.admin:
        return query
    query = query.join(UserClient, UserClient.client_id == Client.id).where(
        UserClient.user_id == user.id
    )
    if need is AccessLevel.edit:
        query = query.where(UserClient.access_level == AccessLevel.edit)
    return query


async def list_clients(
    db: AsyncSession,
    user: User,
    *,
    limit: int,
    offset: int,
    search: str | None,
    need: AccessLevel = AccessLevel.read,
) -> tuple[list[ClientAccessOut], int]:
    query = _visible_clients_query(user, need)
    if search:
        query = query.where(Client.name.ilike(f"%{search.strip()}%"))

    total = await db.scalar(select(func.count()).select_from(query.subquery())) or 0
    result = await db.execute(query.order_by(Client.name).limit(limit).offset(offset))
    items = [
        ClientAccessOut.from_client(client, AccessLevel(level)) for client, level in result.all()
    ]
    return items, total


async def update_client(db: AsyncSession, client: Client, data: ClientUpdate) -> Client:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(client, field, value)
    await db.commit()
    await db.refresh(client)
    return client


async def delete_client(db: AsyncSession, client: Client) -> None:
    await db.delete(client)
    await db.commit()


async def access_level_for(
    db: AsyncSession, user: User, client_id: uuid.UUID
) -> AccessLevel | None:
    """The user's level on a client — `edit` for admins, None when not wired."""
    if user.role is Role.admin:
        return AccessLevel.edit
    link = await db.get(UserClient, (user.id, client_id))
    return link.access_level if link is not None else None


async def user_has_access(
    db: AsyncSession,
    user: User,
    client_id: uuid.UUID,
    need: AccessLevel = AccessLevel.read,
) -> bool:
    level = await access_level_for(db, user, client_id)
    return level is not None and level.allows(need)
