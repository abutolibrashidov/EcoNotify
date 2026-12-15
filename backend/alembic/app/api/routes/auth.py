from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_token_payload, require_authenticated_user
from app.core.database import get_db
from app.models.revoked_token import RevokedToken
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, UserPublic
from app.services.security import create_access_token, verify_password

router = APIRouter(prefix="/auth")


@router.post("/login", response_model=LoginResponse)
async def login(credentials: LoginRequest, session: AsyncSession = Depends(get_db)) -> LoginResponse:
    user = await session.scalar(select(User).where(User.username == credentials.username.strip()))
    if user is None or not user.is_active or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Foydalanuvchi nomi yoki parol noto'g'ri.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return LoginResponse(access_token=create_access_token(str(user.id)), user=UserPublic.model_validate(user))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    payload: dict = Depends(get_current_token_payload),
    _: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> Response:
    expires_at = datetime.fromtimestamp(payload["exp"], tz=UTC)
    if await session.get(RevokedToken, payload["jti"]) is None:
        session.add(RevokedToken(jti=payload["jti"], expires_at=expires_at))
        await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserPublic)
async def get_me(current_user: User = Depends(require_authenticated_user)) -> UserPublic:
    return UserPublic.model_validate(current_user)
