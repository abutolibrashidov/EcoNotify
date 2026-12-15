from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RegionPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    parent_id: UUID | None
    is_active: bool
    created_at: datetime


class RegionListResponse(BaseModel):
    items: list[RegionPublic]
    total: int
