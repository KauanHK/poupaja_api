"""User.is_premium

Revision ID: 5369ce15f20c
Revises: 0847feaf8a7f
Create Date: 2025-12-26 15:58:32.345535

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "5369ce15f20c"
down_revision: Union[str, None] = "0847feaf8a7f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "is_premium", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "is_premium")
