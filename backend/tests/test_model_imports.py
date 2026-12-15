def test_model_registry_imports() -> None:
    from app.models import (  # noqa: PLC0415
        ActivityLog,
        Citizen,
        ImportBatch,
        Region,
        SmsCampaign,
        SmsMessage,
        SmsTemplate,
        User,
    )

    assert all(
        model.__tablename__
        for model in (User, Region, Citizen, ImportBatch, SmsTemplate, SmsCampaign, SmsMessage, ActivityLog)
    )
