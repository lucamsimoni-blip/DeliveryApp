"""Move customer address data to the customer-restaurant association.

Revision ID: a12bc34de567
Revises: 6edd32fc2751
Create Date: 2026-12-31
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a12bc34de567"
down_revision: Union[str, Sequence[str], None] = "6edd32fc2751"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Fail safely rather than discarding a legacy address for a customer
    # that has no restaurant association to receive it.
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM clientes c
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM clientes_restaurantes cr
                    WHERE cr.cliente_id = c.id
                )
            ) THEN
                RAISE EXCEPTION
                    'Migration aborted: at least one customer has no restaurant association';
            END IF;
        END
        $$;
        """
    )

    op.add_column(
        "clientes",
        sa.Column("dni", sa.String(length=20), nullable=True),
    )
    op.create_unique_constraint(
        "uq_clientes_dni",
        "clientes",
        ["dni"],
    )

    op.add_column(
        "clientes_restaurantes",
        sa.Column("direccion", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "clientes_restaurantes",
        sa.Column("preferencias", sa.Text(), nullable=True),
    )

    op.execute(
        """
        UPDATE clientes_restaurantes AS cr
        SET direccion = c.direccion
        FROM clientes AS c
        WHERE c.id = cr.cliente_id
        """
    )

    op.alter_column(
        "clientes_restaurantes",
        "direccion",
        existing_type=sa.String(length=255),
        nullable=False,
    )
    op.drop_column("clientes", "direccion")


def downgrade() -> None:
    op.add_column(
        "clientes",
        sa.Column("direccion", sa.String(length=255), nullable=True),
    )

    # If a customer belongs to multiple restaurants, restore the address
    # from the association with the lowest restaurant_id deterministically.
    op.execute(
        """
        UPDATE clientes AS c
        SET direccion = selected.direccion
        FROM (
            SELECT DISTINCT ON (cliente_id)
                cliente_id,
                direccion
            FROM clientes_restaurantes
            ORDER BY cliente_id, restaurante_id
        ) AS selected
        WHERE selected.cliente_id = c.id
        """
    )

    op.drop_column("clientes_restaurantes", "preferencias")
    op.drop_column("clientes_restaurantes", "direccion")
    op.drop_constraint("uq_clientes_dni", "clientes", type_="unique")
    op.drop_column("clientes", "dni")
