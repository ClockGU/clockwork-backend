"""rename employee.married to single and invert values

Revision ID: a3f9c1d2e7b4
Revises: 36c611e225fd
Create Date: 2026-12-10 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'a3f9c1d2e7b4'
down_revision: Union[str, None] = '36c611e225fd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('employee', 'married', new_column_name='single')
    op.execute('UPDATE employee SET single = NOT single')


def downgrade() -> None:
    op.execute('UPDATE employee SET single = NOT single')
    op.alter_column('employee', 'single', new_column_name='married')
