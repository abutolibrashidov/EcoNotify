import enum
from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin, TimestampMixin, UUIDPrimaryKeyMixin


class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class MessageStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"


class SmsTemplate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "sms_templates"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False
    )

    created_by_user: Mapped["User"] = relationship(back_populates="sms_templates")
    campaigns: Mapped[list["SmsCampaign"]] = relationship(back_populates="template")


class SmsCampaign(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "sms_campaigns"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    template_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("sms_templates.id", ondelete="SET NULL"), index=True, nullable=True
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    total_recipients: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[CampaignStatus] = mapped_column(
        Enum(CampaignStatus, name="campaign_status"), default=CampaignStatus.DRAFT, nullable=False
    )
    created_by: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    template: Mapped["SmsTemplate | None"] = relationship(back_populates="campaigns")
    created_by_user: Mapped["User"] = relationship(back_populates="sms_campaigns")
    messages: Mapped[list["SmsMessage"]] = relationship(back_populates="campaign")


class SmsMessage(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "sms_messages"

    campaign_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("sms_campaigns.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    citizen_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("citizens.id", ondelete="SET NULL"), index=True, nullable=True
    )
    phone_number: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(255), index=True, nullable=True)
    status: Mapped[MessageStatus] = mapped_column(
        Enum(MessageStatus, name="message_status"), default=MessageStatus.PENDING, nullable=False
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    campaign: Mapped["SmsCampaign"] = relationship(back_populates="messages")
    citizen: Mapped["Citizen | None"] = relationship(back_populates="sms_messages")
