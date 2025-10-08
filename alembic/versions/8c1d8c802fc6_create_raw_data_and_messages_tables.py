"""create raw_data and messages tables"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8c1d8c802fc6"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "raw_data",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("source", sa.String, index=True, nullable=False),
        sa.Column("payload", sa.JSON, nullable=True),
        sa.Column(
            "created_at", sa.DateTime, nullable=False, server_default=sa.func.now()
        ),
    )

    op.create_table(
        "messages",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("raw_id", sa.Integer, sa.ForeignKey("raw_data.id"), nullable=False),
        sa.Column("msg", sa.String, nullable=True),
        sa.Column("valor", sa.Integer, nullable=True),
        sa.Column(
            "created_at", sa.DateTime, nullable=False, server_default=sa.func.now()
        ),
    )


def downgrade() -> None:
    op.drop_table("messages")
    op.drop_table("raw_data")
