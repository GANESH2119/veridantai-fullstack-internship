"""Add user roles.

Revision ID: 690e4690f587
Revises: 634f549b9e16
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "690e4690f587"
down_revision = "634f549b9e16"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()

    # Check whether the role column already exists.
    columns = {
        column["name"]
        for column in inspect(bind).get_columns("users")
    }

    if "role" not in columns:
        op.add_column(
            "users",
            sa.Column("role", sa.String(length=20), nullable=True)
        )

    # Assign a temporary role to existing accounts.
    op.execute(
        "UPDATE users SET role = 'admin' WHERE role IS NULL"
    )

    # SQLite-compatible way to enforce NOT NULL and default.
    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column(
            "role",
            existing_type=sa.String(length=20),
            nullable=False,
            server_default="viewer"
        )


def downgrade():
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("role")