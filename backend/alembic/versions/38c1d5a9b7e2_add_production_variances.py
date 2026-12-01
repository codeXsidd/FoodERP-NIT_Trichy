"""Add production yield and material consumption variance fields.

Revision ID: 38c1d5a9b7e2
Revises: 1a3669674ed9
Create Date: 2026-12-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "38c1d5a9b7e2"
down_revision: Union[str, Sequence[str], None] = "1a3669674ed9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "production_costing",
        sa.Column("yield_variance_pct", sa.Float(), nullable=False, server_default="0"),
    )
    op.add_column(
        "production_costing",
        sa.Column("consumption_variances", sa.JSON(), nullable=False, server_default="{}"),
    )


def downgrade() -> None:
    op.drop_column("production_costing", "consumption_variances")
    op.drop_column("production_costing", "yield_variance_pct")
