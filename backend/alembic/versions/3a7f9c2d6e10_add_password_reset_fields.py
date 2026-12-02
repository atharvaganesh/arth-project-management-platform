
"""Add password reset fields to users."""

from alembic import op
import sqlalchemy as sa


revision = "3a7f9c2d6e10"
down_revision = "e85f8afad8d2"
branch_labels = None
depends_on = None


def upgrade():
    """Add password reset columns to the users table."""

    op.add_column(
        "users",
        sa.Column(
            "password_reset_token_hash",
            sa.String(length=64),
            nullable=True,
        ),
    )

    op.add_column(
        "users",
        sa.Column(
            "password_reset_expires_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )


def downgrade():
    """Remove password reset columns if this migration is reverted."""

    op.drop_column("users", "password_reset_expires_at")
    op.drop_column("users", "password_reset_token_hash")
