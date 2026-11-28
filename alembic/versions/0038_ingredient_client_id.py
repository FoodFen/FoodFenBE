"""ingredients: nullable client_id (echoed back to the client)

Revision ID: 0038
Revises: 0037
Create Date: 2026-11-28
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0038"
down_revision: str | None = "0037"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("ingredients", sa.Column("client_id", sa.String(length=64), nullable=True))


def downgrade() -> None:
    op.drop_column("ingredients", "client_id")
