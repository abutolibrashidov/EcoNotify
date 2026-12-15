from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import UserPublic
from app.schemas.user import PasswordResetRequest, UserCreate, UserListResponse, UserStatusUpdate, UserUpdate
from app.services.security import hash_password

router = APIRouter(prefix="/users")


async def get_user_or_404(user_id: UUID, session: AsyncSession) -> User:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Xodim topilmadi.")
    return user


async def username_in_use(username: str, session: AsyncSession, exclude_user_id: UUID | None = None) -> bool:
    statement = select(User.id).where(User.username == username)
    if exclude_user_id is not None:
        statement = statement.where(User.id != exclude_user_id)
    return (await session.scalar(statement)) is not None


@router.get("", response_model=UserListResponse)
async def list_users(
    _: User = Depends(require_admin), session: AsyncSession = Depends(get_db)
) -> UserListResponse:
    users = list((await session.scalars(select(User).order_by(User.created_at.desc()))).all())
    total = await session.scalar(select(func.count()).select_from(User))
    return UserListResponse(items=[UserPublic.model_validate(user) for user in users], total=total or 0)


@router.get("/{user_id}", response_model=UserPublic)
async def get_user(
    user_id: UUID, _: User = Depends(require_admin), session: AsyncSession = Depends(get_db)
) -> UserPublic:
    return UserPublic.model_validate(await get_user_or_404(user_id, session))


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate, _: User = Depends(require_admin), session: AsyncSession = Depends(get_db)
) -> UserPublic:
    if await username_in_use(payload.username, session):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu foydalanuvchi nomi band.")
    user = User(
        full_name=payload.full_name,
        username=payload.username,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return UserPublic.model_validate(user)


@router.patch("/{user_id}", response_model=UserPublic)
async def update_user(
    user_id: UUID,
    payload: UserUpdate,
    _: User = Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> UserPublic:
    user = await get_user_or_404(user_id, session)
    changes = payload.model_dump(exclude_unset=True)
    if "username" in changes and await username_in_use(changes["username"], session, user.id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu foydalanuvchi nomi band.")
    for field, value in changes.items():
        setattr(user, field, value)
    await session.commit()
    await session.refresh(user)
    return UserPublic.model_validate(user)


@router.patch("/{user_id}/status", response_model=UserPublic)
async def update_user_status(
    user_id: UUID,
    payload: UserStatusUpdate,
    _: User = Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> UserPublic:
    user = await get_user_or_404(user_id, session)
    user.is_active = payload.is_active
    await session.commit()
    await session.refresh(user)
    return UserPublic.model_validate(user)


@router.post("/{user_id}/reset-password", status_code=status.HTTP_204_NO_CONTENT)
async def reset_password(
    user_id: UUID,
    payload: PasswordResetRequest,
    _: User = Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> None:
    user = await get_user_or_404(user_id, session)
    user.password_hash = hash_password(payload.password)
    await session.commit()
