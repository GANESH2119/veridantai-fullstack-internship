"""Add user roles

Revision ID: 690e4690f587
Revises: 634f549b9e16
Create Date: 2026-12-24 19:06:26.051615
"""

from alembic import op
import sqlalchemy as sa

revision = '690e4690f587'
down_revision = '634f549b9e16'
branch_labels = None
depends_on = None


def upgrade():
    # Add role column temporarily as nullable
    op.add_column(
        'users',
        sa.Column('role', sa.String(length=20), nullable=True)
    )

    # Give existing users admin access
    op.execute("UPDATE users SET role = 'admin' WHERE role IS NULL")

    # Make role mandatory and set viewer as database default
    op.alter_column(
        'users',
        'role',
        existing_type=sa.String(length=20),
        nullable=False,
        server_default='viewer'
    )


def downgrade():
    op.drop_column('users', 'role')
