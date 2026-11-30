import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..client import service as client_service
from ..client.access import require_client_access
from ..client.models import AccessLevel
from ..database import get_db
from . import service
from .models import OriginalDocument


async def accessible_original(
    original_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OriginalDocument:
    doc = await service.get_original(db, original_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original not found")
    if not await client_service.user_has_access(db, current_user, doc.client_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return doc


async def editable_original(
    doc: OriginalDocument = Depends(accessible_original),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OriginalDocument:
    await require_client_access(doc.client_id, current_user, db, AccessLevel.edit)
    return doc
