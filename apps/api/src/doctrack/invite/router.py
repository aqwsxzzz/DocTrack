import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from .. import ratelimit
from ..auth.dependencies import require_admin
from ..auth.models import User
from ..database import get_db
from . import service
from .models import Invite
from .schemas import (
    InviteCreate,
    InviteCreated,
    InviteListResponse,
    InviteOut,
    InvitePreview,
)

router = APIRouter(prefix="/invites", tags=["invites"])


@router.post("", response_model=InviteCreated, status_code=status.HTTP_201_CREATED)
async def create_invite(
    data: InviteCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> InviteCreated:
    try:
        invite, token = await service.create_invite(db, data, created_by=admin.id)
    except service.UnknownClientError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
        ) from exc
    [out] = await service.build_invite_outs(db, [invite])
    return InviteCreated(invite=out, token=token)


@router.get("", response_model=InviteListResponse)
async def list_invites(
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> InviteListResponse:
    invites, total = await service.list_invites(db, limit=limit, offset=offset)
    return InviteListResponse(items=await service.build_invite_outs(db, invites), total=total)


@router.get("/preview", response_model=InvitePreview)
async def preview_invite(
    request: Request,
    token: str = Query(min_length=1, max_length=128),
    db: AsyncSession = Depends(get_db),
) -> InvitePreview:
    """Public: lets the sign-up page check a link before showing the form."""
    ip = ratelimit.client_ip(request)
    ratelimit.enforce(ratelimit.invite_preview_by_ip, ip)
    ratelimit.invite_preview_by_ip.hit(ip)
    invite = await service.find_usable_invite(db, token)
    if invite is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Invitación inválida o vencida"
        )
    return InvitePreview(email=invite.email, expires_at=invite.expires_at)


@router.post("/{invite_id}/revoke", response_model=InviteOut)
async def revoke_invite(
    invite_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> InviteOut:
    invite = await db.get(Invite, invite_id)
    if invite is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")
    if not await service.revoke_invite(db, invite):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Invite was already used"
        )
    [out] = await service.build_invite_outs(db, [invite])
    return out
