"""insert default roles

Revision ID: 5a9e167801b4
Revises: ed344bd8f8d8
Create Date: 2026-11-29 12:48:37.455415

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5a9e167801b4'
down_revision: Union[str, Sequence[str], None] = 'ed344bd8f8d8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO roles (name) VALUES
            ('admin'), ('doctor'), ('receptionist'), ('patient')
        ON CONFLICT (name) DO NOTHING
        """
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM roles WHERE name IN ('admin', 'doctor', 'receptionist', 'patient')"
    )
