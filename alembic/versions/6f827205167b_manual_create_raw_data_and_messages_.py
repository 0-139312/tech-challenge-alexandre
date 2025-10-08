"""manual create raw_data and messages tables

Revision ID: 6f827205167b
Revises: 8c1d8c802fc6
Create Date: 2025-10-05 22:25:39.055600

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "6f827205167b"
down_revision: Union[str, Sequence[str], None] = "8c1d8c802fc6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
