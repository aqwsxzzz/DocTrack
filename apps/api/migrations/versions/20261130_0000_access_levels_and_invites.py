"""add access_level to user_clients; create invites + invite_grants

Revision ID: 0008_access_levels_and_invites
Revises: 0007_original_description
Create Date: 2026-11-30

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008_access_levels_and_invites"
down_revision: str | None = "0007_original_description"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_access_level = sa.Enum("read", "edit", name="access_level", native_enum=False)


def upgrade() -> None:
    op.execute("SET lock_timeout = '5s'")
    # Existing links had full member rights, so they become `edit` (constant
    # default → instant in PG 11+). New links default to `read` afterwards.
    op.add_column(
        "user_clients",
        sa.Column("access_level", _access_level, server_default="edit", nullable=False),
    )
    op.alter_column("user_clients", "access_level", server_default="read")

    op.create_table(
        "invites",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("label", sa.String(length=255), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("used_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["used_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_invites_created_by", "invites", ["created_by"])

    op.create_table(
        "invite_grants",
        sa.Column("invite_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("access_level", _access_level, nullable=False),
        sa.ForeignKeyConstraint(["invite_id"], ["invites.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("invite_id", "client_id"),
    )
    op.create_index("ix_invite_grants_client_id", "invite_grants", ["client_id"])


def downgrade() -> None:
    op.execute("SET lock_timeout = '5s'")
    op.drop_index("ix_invite_grants_client_id", table_name="invite_grants")
    op.drop_table("invite_grants")
    op.drop_index("ix_invites_created_by", table_name="invites")
    op.drop_table("invites")
    op.drop_column("user_clients", "access_level")
