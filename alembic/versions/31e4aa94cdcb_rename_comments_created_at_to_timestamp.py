"""rename comments.created_at to timestamp

Revision ID: 31e4aa94cdcb
Revises: 5bd3be83674f
Create Date: 2026-08-01 07:27:03.948652

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '31e4aa94cdcb'
down_revision: Union[str, Sequence[str], None] = '5bd3be83674f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column('comments', 'created_at', new_column_name='timestamp')


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column('comments', 'timestamp', new_column_name='created_at')
