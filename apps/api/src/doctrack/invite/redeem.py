"""Sign-up by invite: the only way a new account is created."""

from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import Role, User
from ..auth.schemas import RegisterRequest
from ..auth.security import hash_password
from ..auth.service import get_user_by_email
from ..client.models import UserClient
from .models import Invite
from .service import find_usable_invite


class InvalidInviteError(Exception):
    """Token unknown, already used, expired or revoked."""


class InviteEmailMismatchError(Exception):
    """The invite is locked to a different email."""


class EmailTakenError(Exception):
    """An account with this email already exists."""


def _check_email(invite: Invite, email: str) -> None:
    if invite.email is not None and invite.email.lower() != email.lower():
        raise InviteEmailMismatchError


async def register_with_invite(db: AsyncSession, data: RegisterRequest) -> User:
    """Create the user, apply the invite's grants, and consume the invite — atomically."""
    invite = await find_usable_invite(db, data.invite_token, for_update=True)
    if invite is None:
        raise InvalidInviteError
    _check_email(invite, data.email)
    if await get_user_by_email(db, data.email) is not None:
        raise EmailTakenError

    user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=Role.member,
    )
    db.add(user)
    try:
        await db.flush()
    except IntegrityError as exc:  # concurrent sign-up with the same email
        raise EmailTakenError from exc
    for grant in invite.grants:
        db.add(
            UserClient(
                user_id=user.id,
                client_id=grant.client_id,
                access_level=grant.access_level,
                granted_by=invite.created_by,
            )
        )
    invite.used_at = datetime.now(UTC)
    invite.used_by = user.id
    await db.commit()
    await db.refresh(user)
    return user
