import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.dependencies import get_current_user, require_admin
from ..auth.models import User
from ..database import get_db
from . import members, service
from .models import AccessLevel, Client, UserClient
from .schemas import (
    AddMemberRequest,
    ClientAccessOut,
    ClientCreate,
    ClientListResponse,
    ClientOut,
    ClientUpdate,
    MemberOut,
    UpdateMemberRequest,
)

router = APIRouter(prefix="/clients", tags=["clients"])

_not_found = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")


async def _load_client(db: AsyncSession, client_id: uuid.UUID) -> Client:
    client = await service.get_client(db, client_id)
    if client is None:
        raise _not_found
    return client


async def get_accessible_client(
    client_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ClientAccessOut:
    client = await _load_client(db, client_id)
    level = await service.access_level_for(db, current_user, client_id)
    if level is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return ClientAccessOut.from_client(client, level)


@router.post("", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
async def create_client(
    data: ClientCreate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> Client:
    return await service.create_client(db, data)


@router.get("", response_model=ClientListResponse)
async def list_clients(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    search: str | None = Query(default=None),
    access: AccessLevel = Query(default=AccessLevel.read),
) -> ClientListResponse:
    """Clients the caller can see; `access=edit` narrows to ones they can edit."""
    items, total = await service.list_clients(
        db, current_user, limit=limit, offset=offset, search=search, need=access
    )
    return ClientListResponse(items=items, total=total)


@router.get("/{client_id}", response_model=ClientAccessOut)
async def get_client(
    client: ClientAccessOut = Depends(get_accessible_client),
) -> ClientAccessOut:
    return client


@router.patch("/{client_id}", response_model=ClientOut)
async def update_client(
    client_id: uuid.UUID,
    data: ClientUpdate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> Client:
    client = await _load_client(db, client_id)
    return await service.update_client(db, client, data)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_client(
    client_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    client = await _load_client(db, client_id)
    await service.delete_client(db, client)


@router.get("/{client_id}/members", response_model=list[MemberOut])
async def list_members(
    client_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[MemberOut]:
    await _load_client(db, client_id)
    return await members.list_members(db, client_id)


@router.post(
    "/{client_id}/members", response_model=list[MemberOut], status_code=status.HTTP_201_CREATED
)
async def add_member(
    client_id: uuid.UUID,
    data: AddMemberRequest,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[MemberOut]:
    await _load_client(db, client_id)
    if await db.get(User, data.user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    link = UserClient(
        user_id=data.user_id,
        client_id=client_id,
        access_level=data.access_level,
        granted_by=admin.id,
    )
    if not await members.add_member(db, link):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="User is already a member"
        )
    return await members.list_members(db, client_id)


@router.patch("/{client_id}/members/{user_id}", response_model=list[MemberOut])
async def update_member(
    client_id: uuid.UUID,
    user_id: uuid.UUID,
    data: UpdateMemberRequest,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[MemberOut]:
    await _load_client(db, client_id)
    if not await members.set_member_level(db, client_id, user_id, data.access_level):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
    return await members.list_members(db, client_id)


@router.delete(
    "/{client_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def remove_member(
    client_id: uuid.UUID,
    user_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    await _load_client(db, client_id)
    if not await members.remove_member(db, client_id, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
