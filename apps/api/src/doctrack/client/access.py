"""HTTP guard for client-scoped access, shared by the Library and Vault routers."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import User
from . import service
from .models import AccessLevel


async def require_client_access(
    client_id: uuid.UUID,
    user: User,
    db: AsyncSession,
    need: AccessLevel = AccessLevel.read,
) -> None:
    """404 when the client is missing, 403 when the user's level is below `need`."""
    if await service.get_client(db, client_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    if not await service.user_has_access(db, user, client_id, need):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
