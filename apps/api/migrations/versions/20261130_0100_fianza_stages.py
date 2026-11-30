"""fianza lifecycle: original_documents.stage + original_stage_events

Revision ID: 0009_fianza_stages
Revises: 0008_access_levels_and_invites
Create Date: 2026-11-30

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0009_fianza_stages"
down_revision: str | None = "0008_access_levels_and_invites"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# SQLAlchemy persists enum *names* (not the display values), like tender_type.
_stage = sa.Enum(
    "recibida",
    "entregada",
    "vigente",
    "recuperada",
    "devuelta",
    name="fianza_stage",
    native_enum=False,
)


def upgrade() -> None:
    op.execute("SET lock_timeout = '5s'")
    # Constant default → instant; existing originals start at the first stage.
    op.add_column(
        "original_documents",
        sa.Column("stage", _stage, server_default="recibida", nullable=False),
    )
    op.create_index("ix_original_documents_stage", "original_documents", ["stage"])

    op.create_table(
        "original_stage_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("original_document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stage", _stage, nullable=False),
        sa.Column("performed_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("performed_by_label", sa.String(length=255), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recorded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("file_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["original_document_id"], ["original_documents.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["performed_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["recorded_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["file_id"], ["stored_files.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_original_stage_events_original_document_id",
        "original_stage_events",
        ["original_document_id"],
    )
    # Every existing original gets its opening "recibida" step, dated at creation.
    op.execute(
        """
        INSERT INTO original_stage_events
            (id, original_document_id, stage, occurred_at, recorded_by)
        SELECT gen_random_uuid(), id, 'recibida', created_at, created_by
        FROM original_documents
        """
    )


def downgrade() -> None:
    op.execute("SET lock_timeout = '5s'")
    op.drop_index(
        "ix_original_stage_events_original_document_id", table_name="original_stage_events"
    )
    op.drop_table("original_stage_events")
    op.drop_index("ix_original_documents_stage", table_name="original_documents")
    op.drop_column("original_documents", "stage")
