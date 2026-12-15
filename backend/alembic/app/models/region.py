from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin, UUIDPrimaryKeyMixin


class Region(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "regions"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    parent_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("regions.id", ondelete="RESTRICT"), index=True, nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    parent: Mapped["Region | None"] = relationship(back_populates="children", remote_side="Region.id")
    children: Mapped[list["Region"]] = relationship(back_populates="parent")
    citizens: Mapped[list["Citizen"]] = relationship(back_populates="region")

