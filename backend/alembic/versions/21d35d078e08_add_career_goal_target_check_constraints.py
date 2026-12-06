"""add career goal target check constraints

Revision ID: 21d35d078e08
Revises: 0af70b4a1a19
Create Date: 2026-12-03 15:43:12.690467

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '21d35d078e08'
down_revision: Union[str, Sequence[str], None] = '0af70b4a1a19'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_check_constraint(
        "ck_career_goal_target_simulations_positive",
        "career_goals",
        "target_simulations >= 1",
    )
    op.create_check_constraint(
        "ck_career_goal_target_xp_positive",
        "career_goals",
        "target_xp >= 100",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_career_goal_target_xp_positive",
        "career_goals",
        type_="check",
    )
    op.drop_constraint(
        "ck_career_goal_target_simulations_positive",
        "career_goals",
        type_="check",
    )