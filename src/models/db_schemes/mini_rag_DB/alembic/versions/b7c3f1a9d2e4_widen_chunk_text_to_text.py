"""widen chunk text to text

Revision ID: b7c3f1a9d2e4
Revises: 38e2b45e4a79
Create Date: 2026-05-24 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b7c3f1a9d2e4'
down_revision: Union[str, None] = '38e2b45e4a79'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        'chunks',
        'chunk_text',
        existing_type=sa.String(length=50),
        type_=sa.Text(),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        'chunks',
        'chunk_text',
        existing_type=sa.Text(),
        type_=sa.String(length=50),
        existing_nullable=False,
    )
