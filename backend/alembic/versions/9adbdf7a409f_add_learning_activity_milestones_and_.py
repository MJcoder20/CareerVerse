
"""add learning activity milestones and deadlines

Revision ID: 9adbdf7a409f
Revises: 69ed6b144178
Create Date: 2026-12-07 12:15:24.928470
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9adbdf7a409f"
down_revision: Union[str, Sequence[str], None] = "69ed6b144178"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        "learning_activities",
        sa.Column("target_date", sa.Date(), nullable=True),
    )

    op.add_column(
        "learning_activities",
        sa.Column(
            "milestones",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )

    op.alter_column(
        "learning_activities",
        "milestones",
        server_default=None,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column("learning_activities", "milestones")
    op.drop_column("learning_activities", "target_date")
