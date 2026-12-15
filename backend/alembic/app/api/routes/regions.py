from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_authenticated_user
from app.core.database import get_db
from app.models.region import Region
from app.models.user import User
from app.schemas.region import RegionListResponse, RegionPublic

router = APIRouter(prefix="/regions")


@router.get("", response_model=RegionListResponse)
async def list_regions(
    is_active: bool | None = None,
    _: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> RegionListResponse:
    statement = select(Region).order_by(Region.name.asc())
    if is_active is not None:
        statement = statement.where(Region.is_active == is_active)
    regions = list((await session.scalars(statement)).all())
    return RegionListResponse(items=[RegionPublic.model_validate(region) for region in regions], total=len(regions))


@router.get("/{region_id}", response_model=RegionPublic)
async def get_region(
    region_id: UUID,
    _: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> RegionPublic:
    region = await session.get(Region, region_id)
    if region is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hudud topilmadi.")
    return RegionPublic.model_validate(region)
