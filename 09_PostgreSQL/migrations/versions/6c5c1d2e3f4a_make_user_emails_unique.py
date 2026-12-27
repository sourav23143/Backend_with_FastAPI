"""make user emails unique

Revision ID: 6c5c1d2e3f4a
Revises: 103a8d2d6b25
Create Date: 2026-12-27 20:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "6c5c1d2e3f4a"
down_revision: Union[str, Sequence[str], None] = "103a8d2d6b25"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Remove duplicate accounts, then enforce unique emails."""
    op.execute(
        sa.text(
            """
            WITH ranked AS (
                SELECT
                    id,
                    email,
                    ROW_NUMBER() OVER (
                        PARTITION BY email
                        ORDER BY created_at DESC, id DESC
                    ) AS row_number
                FROM seller
            ),
            kept AS (
                SELECT id, email FROM ranked WHERE row_number = 1
            ),
            duplicates AS (
                SELECT id, email FROM ranked WHERE row_number > 1
            )
            UPDATE shipment AS shipment
            SET seller_id = kept.id
            FROM duplicates
            JOIN kept ON kept.email = duplicates.email
            WHERE shipment.seller_id = duplicates.id
            """
        )
    )
    op.execute(
        sa.text(
            """
            WITH ranked AS (
                SELECT
                    id,
                    email,
                    ROW_NUMBER() OVER (
                        PARTITION BY email
                        ORDER BY created_at DESC, id DESC
                    ) AS row_number
                FROM seller
            ),
            duplicates AS (
                SELECT id FROM ranked WHERE row_number > 1
            )
            DELETE FROM seller
            USING duplicates
            WHERE seller.id = duplicates.id
            """
        )
    )

    op.execute(
        sa.text(
            """
            WITH ranked AS (
                SELECT
                    id,
                    email,
                    ROW_NUMBER() OVER (
                        PARTITION BY email
                        ORDER BY created_at DESC, id DESC
                    ) AS row_number
                FROM delivery_partner
            ),
            kept AS (
                SELECT id, email FROM ranked WHERE row_number = 1
            ),
            duplicates AS (
                SELECT id, email FROM ranked WHERE row_number > 1
            )
            UPDATE shipment AS shipment
            SET delivery_partner_id = kept.id
            FROM duplicates
            JOIN kept ON kept.email = duplicates.email
            WHERE shipment.delivery_partner_id = duplicates.id
            """
        )
    )
    op.execute(
        sa.text(
            """
            WITH ranked AS (
                SELECT
                    id,
                    email,
                    ROW_NUMBER() OVER (
                        PARTITION BY email
                        ORDER BY created_at DESC, id DESC
                    ) AS row_number
                FROM delivery_partner
            ),
            duplicates AS (
                SELECT id FROM ranked WHERE row_number > 1
            )
            DELETE FROM delivery_partner
            USING duplicates
            WHERE delivery_partner.id = duplicates.id
            """
        )
    )

    op.create_unique_constraint("uq_seller_email", "seller", ["email"])
    op.create_unique_constraint(
        "uq_delivery_partner_email",
        "delivery_partner",
        ["email"],
    )


def downgrade() -> None:
    """Remove unique email constraints."""
    op.drop_constraint("uq_delivery_partner_email", "delivery_partner", type_="unique")
    op.drop_constraint("uq_seller_email", "seller", type_="unique")
