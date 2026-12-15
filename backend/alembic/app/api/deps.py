from datetime import datetime
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.revoked_token import RevokedToken
from app.models.user import User, UserRole
from app.services.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Autentifikatsiya ma'lumotlari noto'g'ri.",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise credentials_exception()
    try:
        return decode_access_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise credentials_exception() from exc


async def get_current_user(
    payload: dict = Depends(get_current_token_payload),
    session: AsyncSession = Depends(get_db),
) -> User:
    try:
        user_id = UUID(payload["sub"])
        jti = payload["jti"]
    except (KeyError, ValueError, TypeError) as exc:
        raise credentials_exception() from exc

    if await session.get(RevokedToken, jti) is not None:
        raise credentials_exception()

    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise credentials_exception()
    return user


async def require_authenticated_user(current_user: User = Depends(get_current_user)) -> User:
    return current_user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu amal faqat administratorlar uchun ruxsat etilgan.",
        )
    return current_user
