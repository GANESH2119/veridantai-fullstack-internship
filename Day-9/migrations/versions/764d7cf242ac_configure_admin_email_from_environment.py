"""Configure admin email from environment."""

import os
from alembic import op
import sqlalchemy as sa

revision = "764d7cf242ac"
down_revision = "35adfeb39765"
branch_labels = None
depends_on = None


def upgrade():
    admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()

    if not admin_email:
        raise RuntimeError(
            "ADMIN_EMAIL must be configured before running this migration."
        )

    connection = op.get_bind()

    admin_exists = connection.execute(
        sa.text(
            "SELECT COUNT(*) FROM users WHERE LOWER(email) = :email"
        ),
        {"email": admin_email}
    ).scalar()

    if not admin_exists:
        raise RuntimeError(
            "The configured ADMIN_EMAIL account does not exist."
        )

    # Make all existing accounts viewers first.
    connection.execute(
        sa.text("UPDATE users SET role = 'viewer'")
    )

    # Promote only the configured admin account.
    connection.execute(
        sa.text(
            "UPDATE users SET role = 'admin' "
            "WHERE LOWER(email) = :email"
        ),
        {"email": admin_email}
    )


def downgrade():
    # Keep current roles unchanged when rolling back.
    pass
