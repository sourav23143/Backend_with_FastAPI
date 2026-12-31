"""rename client contact phone

Revision ID: acfd40eb0ea1
Revises: b182a0d953ec
Create Date: 2026-12-31 22:35:51.288909

"""
from typing import Sequence, Union

import sqlmodel
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'acfd40eb0ea1'
down_revision: Union[str, Sequence[str], None] = 'b182a0d953ec'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "shipment",
        "client_conatact_phone",
        existing_type=sa.String(),
        existing_nullable=True,
        new_column_name="client_contact_phone",
    )

def downgrade() -> None:
    op.alter_column(
        "shipment",
        "client_contact_phone",
        existing_type=sa.String(),
        existing_nullable=True,
        new_column_name="client_conatact_phone",
    )