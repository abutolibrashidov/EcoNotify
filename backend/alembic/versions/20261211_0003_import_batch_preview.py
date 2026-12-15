"""Store temporary workbook and import preview metadata.

Revision ID: 20261211_0003
Revises: 20261210_0002
Create Date: 2026-12-11 00:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20261211_0003"
down_revision = "20261210_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("import_batches", sa.Column("worksheet_name", sa.String(length=255), nullable=True))
    op.add_column("import_batches", sa.Column("column_mapping", postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column("import_batches", sa.Column("preview_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column("import_batches", sa.Column("workbook_data", sa.LargeBinary(), nullable=True))


def downgrade() -> None:
    op.drop_column("import_batches", "workbook_data")
    op.drop_column("import_batches", "preview_data")
    op.drop_column("import_batches", "column_mapping")
    op.drop_column("import_batches", "worksheet_name")
