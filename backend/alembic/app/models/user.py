import enum

from sqlalchemy import Boolean, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OPERATOR = "operator"


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"), default=UserRole.OPERATOR, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    import_batches: Mapped[list["ImportBatch"]] = relationship(back_populates="uploaded_by_user")
    sms_templates: Mapped[list["SmsTemplate"]] = relationship(back_populates="created_by_user")
    sms_campaigns: Mapped[list["SmsCampaign"]] = relationship(back_populates="created_by_user")
    activity_logs: Mapped[list["ActivityLog"]] = relationship(back_populates="user")
