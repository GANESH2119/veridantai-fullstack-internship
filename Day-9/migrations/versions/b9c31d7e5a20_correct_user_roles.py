"""Correct existing user roles."""

import os
from alembic import op

revision = "b9c31d7e5a20"
down_revision = "a8d92f4c1b70"
branch_labels = None
depends_on = None


def upgrade():
    # Make every existing account a viewer first.
    op.execute("UPDATE users SET role = 'viewer'")

    # Promote only the account configured through ADMIN_EMAIL.
    admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()

    if admin_email:
        op.execute(
            "UPDATE users SET role = 'admin' "
            "WHERE LOWER(email) = '{}'".format(
                admin_email.replace("'", "''")
            )
        )


def downgrade():
    # Do not restore previous insecure role assignments.
    pass
