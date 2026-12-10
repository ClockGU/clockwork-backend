"""add nullable city to employee

Revision ID: b7e2d4f1c9a6
Revises: a3f9c1d2e7b4
Create Date: 2026-12-10 12:30:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel
from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'b7e2d4f1c9a6'
down_revision: Union[str, None] = 'a3f9c1d2e7b4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('employee', sa.Column('city', sqlmodel.sql.sqltypes.AutoString(), nullable=True))


def downgrade() -> None:
    op.drop_column('employee', 'city')
