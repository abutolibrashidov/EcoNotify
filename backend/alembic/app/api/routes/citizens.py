from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_authenticated_user
from app.core.database import get_db
from app.models.citizen import Citizen
from app.models.region import Region
from app.models.user import User
from app.schemas.citizen import (
    CitizenCreate,
    CitizenListResponse,
    CitizenPublic,
    CitizenQuery,
    CitizenStatusUpdate,
    CitizenUpdate,
)
from app.services.activity_log import log_activity

router = APIRouter(prefix="/citizens")


async def get_citizen_or_404(citizen_id: UUID, session: AsyncSession) -> Citizen:
    citizen = await session.get(Citizen, citizen_id)
    if citizen is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fuqaro topilmadi.")
    return citizen


async def validate_region(region_id: UUID | None, session: AsyncSession) -> None:
    if region_id is None:
        return
    region = await session.get(Region, region_id)
    if region is None or not region.is_active:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Hudud topilmadi yoki faol emas.",
        )


def citizen_statement(query: CitizenQuery):
    statement = select(Citizen)
    count_statement = select(func.count()).select_from(Citizen)
    filters = []

    if query.search:
        pattern = f"%{query.search}%"
        filters.append(or_(Citizen.full_name.ilike(pattern), Citizen.phone_number.ilike(pattern)))
    if query.region_id:
        region_and_districts = select(Region.id).where(
            or_(Region.id == query.region_id, Region.parent_id == query.region_id)
        )
        filters.append(Citizen.region_id.in_(region_and_districts))
    if query.district_id:
        filters.append(Citizen.region_id == query.district_id)
    if query.is_active is not None:
        filters.append(Citizen.is_active == query.is_active)

    if filters:
        statement = statement.where(*filters)
        count_statement = count_statement.where(*filters)

    sort_column = {
        "name": Citizen.full_name,
        "debt_amount": Citizen.debt_amount,
        "created_at": Citizen.created_at,
    }[query.sort_by]
    order_expression = sort_column.asc() if query.sort_order == "asc" else sort_column.desc()
    return statement.order_by(order_expression).offset((query.page - 1) * query.page_size).limit(query.page_size), count_statement


@router.get("", response_model=CitizenListResponse)
async def list_citizens(
    query: CitizenQuery = Depends(),
    _: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> CitizenListResponse:
    statement, count_statement = citizen_statement(query)
    citizens = list((await session.scalars(statement)).all())
    total = await session.scalar(count_statement)
    return CitizenListResponse(
        items=[CitizenPublic.model_validate(citizen) for citizen in citizens],
        total=total or 0,
        page=query.page,
        page_size=query.page_size,
    )


@router.get("/{citizen_id}", response_model=CitizenPublic)
async def get_citizen(
    citizen_id: UUID,
    _: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> CitizenPublic:
    return CitizenPublic.model_validate(await get_citizen_or_404(citizen_id, session))


@router.post("", response_model=CitizenPublic, status_code=status.HTTP_201_CREATED)
async def create_citizen(
    payload: CitizenCreate,
    current_user: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> CitizenPublic:
    await validate_region(payload.region_id, session)
    citizen = Citizen(**payload.model_dump(), is_active=True)
    session.add(citizen)
    await session.flush()
    log_activity(
        session,
        user=current_user,
        action="citizen.created",
        entity_type="citizen",
        entity_id=citizen.id,
        details={"region_id": str(citizen.region_id) if citizen.region_id else None, "debt_amount": str(citizen.debt_amount)},
    )
    await session.commit()
    await session.refresh(citizen)
    return CitizenPublic.model_validate(citizen)


@router.patch("/{citizen_id}", response_model=CitizenPublic)
async def update_citizen(
    citizen_id: UUID,
    payload: CitizenUpdate,
    current_user: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> CitizenPublic:
    citizen = await get_citizen_or_404(citizen_id, session)
    changes = payload.model_dump(exclude_unset=True)
    if "region_id" in changes:
        await validate_region(changes["region_id"], session)

    old_debt_amount = citizen.debt_amount
    for field, value in changes.items():
        setattr(citizen, field, value)

    if changes:
        details = {"changed_fields": sorted(changes)}
        if "debt_amount" in changes:
            details["debt_amount"] = {"from": str(old_debt_amount), "to": str(citizen.debt_amount)}
        log_activity(
            session,
            user=current_user,
            action="citizen.updated",
            entity_type="citizen",
            entity_id=citizen.id,
            details=details,
        )
        await session.commit()
        await session.refresh(citizen)
    return CitizenPublic.model_validate(citizen)


@router.patch("/{citizen_id}/status", response_model=CitizenPublic)
async def update_citizen_status(
    citizen_id: UUID,
    payload: CitizenStatusUpdate,
    current_user: User = Depends(require_authenticated_user),
    session: AsyncSession = Depends(get_db),
) -> CitizenPublic:
    citizen = await get_citizen_or_404(citizen_id, session)
    if citizen.is_active != payload.is_active:
        citizen.is_active = payload.is_active
        log_activity(
            session,
            user=current_user,
            action="citizen.status_changed",
            entity_type="citizen",
            entity_id=citizen.id,
            details={"is_active": citizen.is_active},
        )
        await session.commit()
        await session.refresh(citizen)
    return CitizenPublic.model_validate(citizen)
