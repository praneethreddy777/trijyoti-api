"""add_ingestion_tables

Revision ID: b8c9f4e12a6d
Revises: 50947e7190cf
Create Date: 2026-04-13 16:35:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "b8c9f4e12a6d"
down_revision: Union[str, None] = "50947e7190cf"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_exists(inspector: sa.Inspector, table_name: str) -> bool:
    return table_name in inspector.get_table_names(schema="public")


def _index_exists(inspector: sa.Inspector, table_name: str, index_name: str) -> bool:
    return any(
        index["name"] == index_name for index in inspector.get_indexes(table_name, schema="public")
    )


def _set_default_if_missing(
    inspector: sa.Inspector,
    table_name: str,
    column_name: str,
    default_sql: str,
) -> None:
    columns = inspector.get_columns(table_name, schema="public")
    for column in columns:
        if column["name"] == column_name and column.get("default") is None:
            op.execute(
                f"ALTER TABLE {table_name} ALTER COLUMN {column_name} SET DEFAULT {default_sql}"
            )
            return


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";')

    if not _table_exists(inspector, "study_materials"):
        op.create_table(
            "study_materials",
            sa.Column(
                "id",
                postgresql.UUID(as_uuid=True),
                server_default=sa.text("uuid_generate_v4()"),
                nullable=False,
            ),
            sa.Column("title", sa.String(), nullable=False),
            sa.Column("type", sa.String(), nullable=False),
            sa.Column("subject", sa.String(), nullable=False),
            sa.Column("class_level", sa.String(), nullable=True),
            sa.Column("author", sa.String(), nullable=True),
            sa.Column("edition", sa.String(), nullable=True),
            sa.Column("total_pages", sa.Integer(), nullable=True),
            sa.Column("total_chapters", sa.Integer(), nullable=True),
            sa.Column("total_chunks", sa.Integer(), server_default="0", nullable=False),
            sa.Column("r2_path", sa.String(), nullable=False),
            sa.Column(
                "r2_bucket",
                sa.String(),
                server_default="trijyothi-pdfs",
                nullable=True,
            ),
            sa.Column("file_size_mb", sa.Float(), nullable=True),
            sa.Column(
                "processing_status",
                sa.String(),
                server_default="pending",
                nullable=True,
            ),
            sa.Column("processing_error", sa.Text(), nullable=True),
            sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("qdrant_collection", sa.String(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=True,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=True,
            ),
            sa.PrimaryKeyConstraint("id", name=op.f("pk_study_materials")),
        )
    else:
        _set_default_if_missing(inspector, "study_materials", "total_chunks", "0")
        _set_default_if_missing(inspector, "study_materials", "r2_bucket", "'trijyothi-pdfs'")
        _set_default_if_missing(
            inspector, "study_materials", "processing_status", "'pending'"
        )

    if not _index_exists(inspector, "study_materials", op.f("ix_study_materials_subject")):
        op.create_index(
            op.f("ix_study_materials_subject"),
            "study_materials",
            ["subject"],
            unique=False,
        )
    if not _index_exists(
        inspector, "study_materials", op.f("ix_study_materials_processing_status")
    ):
        op.create_index(
            op.f("ix_study_materials_processing_status"),
            "study_materials",
            ["processing_status"],
            unique=False,
        )

    if not _table_exists(inspector, "ingestion_jobs"):
        op.create_table(
            "ingestion_jobs",
            sa.Column(
                "id",
                postgresql.UUID(as_uuid=True),
                server_default=sa.text("uuid_generate_v4()"),
                nullable=False,
            ),
            sa.Column("material_id", postgresql.UUID(as_uuid=True), nullable=True),
            sa.Column("job_type", sa.String(), nullable=False),
            sa.Column("status", sa.String(), server_default="pending", nullable=True),
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("total_items", sa.Integer(), server_default="0", nullable=True),
            sa.Column("processed_items", sa.Integer(), server_default="0", nullable=True),
            sa.Column("error_log", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=True,
            ),
            sa.ForeignKeyConstraint(
                ["material_id"],
                ["study_materials.id"],
                name=op.f("fk_ingestion_jobs_material_id_study_materials"),
            ),
            sa.PrimaryKeyConstraint("id", name=op.f("pk_ingestion_jobs")),
        )
    else:
        _set_default_if_missing(inspector, "ingestion_jobs", "status", "'pending'")
        _set_default_if_missing(inspector, "ingestion_jobs", "total_items", "0")
        _set_default_if_missing(inspector, "ingestion_jobs", "processed_items", "0")

    if not _index_exists(
        inspector, "ingestion_jobs", op.f("ix_ingestion_jobs_material_id")
    ):
        op.create_index(
            op.f("ix_ingestion_jobs_material_id"),
            "ingestion_jobs",
            ["material_id"],
            unique=False,
        )
    if not _index_exists(inspector, "ingestion_jobs", op.f("ix_ingestion_jobs_status")):
        op.create_index(
            op.f("ix_ingestion_jobs_status"),
            "ingestion_jobs",
            ["status"],
            unique=False,
        )


def downgrade() -> None:
    op.drop_index(op.f("ix_ingestion_jobs_status"), table_name="ingestion_jobs")
    op.drop_index(op.f("ix_ingestion_jobs_material_id"), table_name="ingestion_jobs")
    op.drop_table("ingestion_jobs")

    op.drop_index(
        op.f("ix_study_materials_processing_status"),
        table_name="study_materials",
    )
    op.drop_index(op.f("ix_study_materials_subject"), table_name="study_materials")
    op.drop_table("study_materials")
