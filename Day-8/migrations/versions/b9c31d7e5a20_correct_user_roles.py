"""Correct existing user roles."""

from alembic import op

revision = "b9c31d7e5a20"
down_revision = "a8d92f4c1b70"
branch_labels = None
depends_on = None


def upgrade():
    # Make every existing account a viewer first.
    op.execute("UPDATE users SET role = 'viewer'")

    # Keep only the designated account as admin.
    op.execute(
        "UPDATE users SET role = 'admin' "
        "WHERE LOWER(email) = 'abhi@gmail.com'"
    )


def downgrade():
    # Do not restore the previous insecure role assignments.
    pass
