"""update paytaxer_snapshot table

Revision ID: b999ff6dc178
Revises: 4d8ca107e1ae
Create Date: 2026-06-09 17:39:20.676819

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b999ff6dc178'
down_revision: Union[str, Sequence[str], None] = '4d8ca107e1ae'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
