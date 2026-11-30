from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .. import ratelimit
from ..database import get_db
from ..invite import redeem
from . import service
from .dependencies import get_current_user, require_admin
from .models import User
from .schemas import (
    AuthResponse,
    ChangePasswordRequest,
    LoginRequest,
    RegisterRequest,
    UserOut,
)
from .security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


def _auth_response(user: User) -> AuthResponse:
    token = create_access_token(subject=str(user.id), role=user.role.value)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)
) -> AuthResponse:
    """Invite-only sign-up: there is no public registration."""
    ip = ratelimit.client_ip(request)
    ratelimit.enforce(ratelimit.register_by_ip, ip)
    ratelimit.register_by_ip.hit(ip)
    try:
        user = await redeem.register_with_invite(db, data)
    except redeem.InvalidInviteError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invitación inválida o vencida"
        ) from exc
    except redeem.InviteEmailMismatchError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta invitación es para otro correo electrónico",
        ) from exc
    except redeem.EmailTakenError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        ) from exc
    return _auth_response(user)


@router.post("/login", response_model=AuthResponse)
async def login(
    data: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)
) -> AuthResponse:
    ip, account = ratelimit.client_ip(request), data.email.lower()
    ratelimit.enforce(ratelimit.login_by_ip, ip)
    ratelimit.enforce(ratelimit.login_by_email, account)
    user = await service.authenticate_user(db, data.email, data.password)
    if user is None:
        ratelimit.login_by_ip.hit(ip)
        ratelimit.login_by_email.hit(account)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    ratelimit.login_by_email.reset(account)
    return _auth_response(user)


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    key = str(current_user.id)
    ratelimit.enforce(ratelimit.password_change_by_user, key)
    changed = await service.change_password(
        db, current_user, data.current_password, data.new_password
    )
    if not changed:
        ratelimit.password_change_by_user.hit(key)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual es incorrecta",
        )


@router.get("/users", response_model=list[UserOut])
async def list_users(
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> list[User]:
    result = await db.execute(select(User).order_by(User.full_name))
    return list(result.scalars().all())
