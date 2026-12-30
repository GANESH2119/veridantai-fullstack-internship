"""Add audit logs and login protection fields."""

from alembic import op
import sqlalchemy as sa


revision = "a8d92f4c1b70"
down_revision = "690e4690f587"
branch_labels = None
depends_on = None


def upgrade():

    op.add_column(
        "users",
        sa.Column(
            "failed_login_attempts",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0")
        )
    )

    op.add_column(
        "users",
        sa.Column(
            "locked_until",
            sa.DateTime(timezone=True),
            nullable=True
        )
    )

    op.create_table(
        "audit_logs",

        sa.Column("id", sa.Integer(), primary_key=True),

        sa.Column(
            "actor_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True
        ),

        sa.Column("actor_email", sa.String(120), nullable=True),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.Integer(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False
        )
    )

    op.create_index(
        "ix_audit_logs_created_at",
        "audit_logs",
        ["created_at"],
        unique=False
    )


def downgrade():

    op.drop_index(
        "ix_audit_logs_created_at",
        table_name="audit_logs"
    )

    op.drop_table("audit_logs")

    op.drop_column("users", "locked_until")
    op.drop_column("users", "failed_login_attempts")
