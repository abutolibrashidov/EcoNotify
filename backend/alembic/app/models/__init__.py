"""SQLAlchemy model registry for Alembic metadata discovery."""

from app.models.activity_log import ActivityLog
from app.models.base import Base
from app.models.citizen import Citizen
from app.models.import_batch import ImportBatch, ImportStatus
from app.models.region import Region
from app.models.revoked_token import RevokedToken
from app.models.sms import CampaignStatus, MessageStatus, SmsCampaign, SmsMessage, SmsTemplate
from app.models.user import User, UserRole

__all__ = [
    "ActivityLog",
    "Base",
    "CampaignStatus",
    "Citizen",
    "ImportBatch",
    "ImportStatus",
    "MessageStatus",
    "Region",
    "RevokedToken",
    "SmsCampaign",
    "SmsMessage",
    "SmsTemplate",
    "User",
    "UserRole",
]
