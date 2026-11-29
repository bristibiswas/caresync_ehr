"""add patient mrn sequence

Revision ID: ed344bd8f8d8
Revises: 83103f697205
Create Date: 2026-11-29 12:41:22.569542

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ed344bd8f8d8'
down_revision: Union[str, Sequence[str], None] = '83103f697205'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE SEQUENCE patient_mrn_seq START WITH 1001")


def downgrade() -> None:
    op.execute("DROP SEQUENCE patient_mrn_seq")
