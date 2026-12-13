"""create sai_assign_weight table

Revision ID: 20261213_0001
Revises:
Create Date: 2026-12-13
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "20261213_0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "sai_assign_weight",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("site_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("specialty_weight", sa.Float(), nullable=False),
        sa.Column("load_weight", sa.Float(), nullable=False),
        sa.Column("conversion_weight", sa.Float(), nullable=False),
        sa.Column("rotation_weight", sa.Float(), nullable=False),
        sa.Column("history_weight", sa.Float(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_sai_assign_weight_site_id", "sai_assign_weight", ["site_id"])


def downgrade() -> None:
    op.drop_index("ix_sai_assign_weight_site_id", table_name="sai_assign_weight")
    op.drop_table("sai_assign_weight")
