"""Create the EcoNotify initial database schema.

Revision ID: 20261210_0001
Revises:
Create Date: 2026-12-10 00:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20261210_0001"
down_revision = None
branch_labels = None
depends_on = None


user_role = postgresql.ENUM("admin", "operator", name="user_role", create_type=False)
import_status = postgresql.ENUM(
    "pending", "processing", "completed", "failed", name="import_status", create_type=False
)
campaign_status = postgresql.ENUM(
    "draft", "pending", "processing", "completed", "failed", name="campaign_status", create_type=False
)
message_status = postgresql.ENUM(
    "pending", "sent", "delivered", "failed", name="message_status", create_type=False
)


def upgrade() -> None:
    bind = op.get_bind()
    user_role.create(bind, checkfirst=True)
    import_status.create(bind, checkfirst=True)
    campaign_status.create(bind, checkfirst=True)
    message_status.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("username", sa.String(length=100), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("username", name="uq_users_username"),
    )
    op.create_table(
        "regions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["parent_id"], ["regions.id"], name="fk_regions_parent_id_regions", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_regions"),
    )
    op.create_index("ix_regions_parent_id", "regions", ["parent_id"], unique=False)
    op.create_table(
        "citizens",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("external_id", sa.String(length=255), nullable=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("phone_number", sa.String(length=50), nullable=True),
        sa.Column("address", sa.String(length=500), nullable=True),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("debt_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("last_imported_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["region_id"], ["regions.id"], name="fk_citizens_region_id_regions", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_citizens"),
    )
    op.create_index("ix_citizens_external_id", "citizens", ["external_id"], unique=False)
    op.create_index("ix_citizens_region_id", "citizens", ["region_id"], unique=False)
    op.create_table(
        "import_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("uploaded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("total_rows", sa.Integer(), nullable=False),
        sa.Column("imported_rows", sa.Integer(), nullable=False),
        sa.Column("updated_rows", sa.Integer(), nullable=False),
        sa.Column("skipped_rows", sa.Integer(), nullable=False),
        sa.Column("failed_rows", sa.Integer(), nullable=False),
        sa.Column("status", import_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"], name="fk_import_batches_uploaded_by_users", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_import_batches"),
    )
    op.create_index("ix_import_batches_uploaded_by", "import_batches", ["uploaded_by"], unique=False)
    op.create_table(
        "sms_templates",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], name="fk_sms_templates_created_by_users", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_sms_templates"),
    )
    op.create_index("ix_sms_templates_created_by", "sms_templates", ["created_by"], unique=False)
    op.create_table(
        "sms_campaigns",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("template_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("total_recipients", sa.Integer(), nullable=False),
        sa.Column("status", campaign_status, nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["template_id"], ["sms_templates.id"], name="fk_sms_campaigns_template_id_sms_templates", ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], name="fk_sms_campaigns_created_by_users", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_sms_campaigns"),
    )
    op.create_index("ix_sms_campaigns_template_id", "sms_campaigns", ["template_id"], unique=False)
    op.create_index("ix_sms_campaigns_created_by", "sms_campaigns", ["created_by"], unique=False)
    op.create_table(
        "sms_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("campaign_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("citizen_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("phone_number", sa.String(length=50), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("provider_message_id", sa.String(length=255), nullable=True),
        sa.Column("status", message_status, nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["campaign_id"], ["sms_campaigns.id"], name="fk_sms_messages_campaign_id_sms_campaigns", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["citizen_id"], ["citizens.id"], name="fk_sms_messages_citizen_id_citizens", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_sms_messages"),
    )
    op.create_index("ix_sms_messages_campaign_id", "sms_messages", ["campaign_id"], unique=False)
    op.create_index("ix_sms_messages_citizen_id", "sms_messages", ["citizen_id"], unique=False)
    op.create_index("ix_sms_messages_provider_message_id", "sms_messages", ["provider_message_id"], unique=False)
    op.create_table(
        "activity_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=100), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_activity_logs_user_id_users", ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_activity_logs"),
    )
    op.create_index("ix_activity_logs_user_id", "activity_logs", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_activity_logs_user_id", table_name="activity_logs")
    op.drop_table("activity_logs")
    op.drop_index("ix_sms_messages_provider_message_id", table_name="sms_messages")
    op.drop_index("ix_sms_messages_citizen_id", table_name="sms_messages")
    op.drop_index("ix_sms_messages_campaign_id", table_name="sms_messages")
    op.drop_table("sms_messages")
    op.drop_index("ix_sms_campaigns_created_by", table_name="sms_campaigns")
    op.drop_index("ix_sms_campaigns_template_id", table_name="sms_campaigns")
    op.drop_table("sms_campaigns")
    op.drop_index("ix_sms_templates_created_by", table_name="sms_templates")
    op.drop_table("sms_templates")
    op.drop_index("ix_import_batches_uploaded_by", table_name="import_batches")
    op.drop_table("import_batches")
    op.drop_index("ix_citizens_region_id", table_name="citizens")
    op.drop_index("ix_citizens_external_id", table_name="citizens")
    op.drop_table("citizens")
    op.drop_index("ix_regions_parent_id", table_name="regions")
    op.drop_table("regions")
    op.drop_table("users")

    bind = op.get_bind()
    message_status.drop(bind, checkfirst=True)
    campaign_status.drop(bind, checkfirst=True)
    import_status.drop(bind, checkfirst=True)
    user_role.drop(bind, checkfirst=True)
