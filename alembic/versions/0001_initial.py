from __future__ import annotations

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "work_families",
        sa.Column("work_family_id", sa.String(length=128), primary_key=True),
        sa.Column("canonical_title", sa.String(length=1024), nullable=False),
        sa.Column("first_public_date", sa.Date(), nullable=True),
        sa.Column("first_public_date_confidence", sa.Float(), nullable=False),
        sa.Column("audit_status", sa.String(length=64), nullable=False),
    )
    op.create_table(
        "papers",
        sa.Column("paper_id", sa.String(length=128), primary_key=True),
        sa.Column("work_family_id", sa.String(length=128), nullable=False),
        sa.Column("doi", sa.String(length=512), nullable=True),
        sa.Column("title", sa.String(length=1024), nullable=False),
        sa.Column("abstract", sa.String(), nullable=True),
        sa.Column("venue", sa.String(length=512), nullable=True),
        sa.Column("publication_year", sa.Integer(), nullable=True),
        sa.Column("openalex_id", sa.String(length=256), nullable=True),
        sa.Column("arxiv_id", sa.String(length=256), nullable=True),
        sa.Column("public_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["work_family_id"], ["work_families.work_family_id"]),
    )
    op.create_index("ix_papers_work_family_id", "papers", ["work_family_id"])
    op.create_table(
        "source_spans",
        sa.Column("source_span_id", sa.String(length=128), primary_key=True),
        sa.Column("paper_id", sa.String(length=128), nullable=False),
        sa.Column("work_family_id", sa.String(length=128), nullable=False),
        sa.Column("section_id", sa.String(length=128), nullable=False),
        sa.Column("snapshot_id", sa.String(length=128), nullable=False),
        sa.Column("canonical_section_type", sa.String(length=64), nullable=False),
        sa.Column("text", sa.String(), nullable=False),
        sa.Column("char_start", sa.Integer(), nullable=False),
        sa.Column("char_end", sa.Integer(), nullable=False),
        sa.Column("span_hash", sa.String(length=128), nullable=False),
        sa.Column("source_document_type", sa.String(length=64), nullable=False),
        sa.Column("source_path", sa.String(length=2048), nullable=True),
        sa.Column("source_artifact_hash", sa.String(length=128), nullable=True),
        sa.Column("intermediate_artifact_path", sa.String(length=2048), nullable=True),
        sa.Column("intermediate_artifact_hash", sa.String(length=128), nullable=True),
        sa.Column("extraction_artifact_id", sa.String(length=128), nullable=True),
        sa.Column("parser_name", sa.String(length=128), nullable=False),
        sa.Column("parser_version", sa.String(length=64), nullable=False),
        sa.Column("normalizer_version", sa.String(length=64), nullable=False),
        sa.Column("cutoff_visible", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["paper_id"], ["papers.paper_id"]),
        sa.ForeignKeyConstraint(["work_family_id"], ["work_families.work_family_id"]),
    )
    op.create_index("ix_source_spans_paper_id", "source_spans", ["paper_id"])
    op.create_index("ix_source_spans_snapshot_id", "source_spans", ["snapshot_id"])
    op.create_index("ix_source_spans_work_family_id", "source_spans", ["work_family_id"])
    op.create_table(
        "atomic_claims",
        sa.Column("claim_id", sa.String(length=128), primary_key=True),
        sa.Column("source_span_id", sa.String(length=128), nullable=False),
        sa.Column("paper_id", sa.String(length=128), nullable=False),
        sa.Column("work_family_id", sa.String(length=128), nullable=False),
        sa.Column("claim_type", sa.String(length=64), nullable=False),
        sa.Column("claim_text", sa.String(), nullable=False),
        sa.Column("claim_origin", sa.String(length=64), nullable=False),
        sa.Column("subject_text", sa.String(), nullable=False),
        sa.Column("relation_text", sa.String(), nullable=False),
        sa.Column("object_text", sa.String(), nullable=False),
        sa.Column("extraction_confidence", sa.Float(), nullable=False),
        sa.Column("cutoff_visible", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.ForeignKeyConstraint(["paper_id"], ["papers.paper_id"]),
        sa.ForeignKeyConstraint(["source_span_id"], ["source_spans.source_span_id"]),
        sa.ForeignKeyConstraint(["work_family_id"], ["work_families.work_family_id"]),
    )
    op.create_index("ix_atomic_claims_paper_id", "atomic_claims", ["paper_id"])
    op.create_index("ix_atomic_claims_source_span_id", "atomic_claims", ["source_span_id"])
    op.create_index("ix_atomic_claims_work_family_id", "atomic_claims", ["work_family_id"])
    op.create_table(
        "evidence_records",
        sa.Column("evidence_id", sa.String(length=128), primary_key=True),
        sa.Column("source_span_id", sa.String(length=128), nullable=False),
        sa.Column("evidence_type", sa.String(length=128), nullable=False),
        sa.Column("method", sa.String(), nullable=True),
        sa.Column("observed_signal", sa.String(), nullable=False),
        sa.Column("measured_quantity", sa.JSON(), nullable=False),
        sa.Column("sample_context", sa.String(), nullable=True),
        sa.Column("evidence_confidence", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["source_span_id"], ["source_spans.source_span_id"]),
    )
    op.create_index("ix_evidence_records_source_span_id", "evidence_records", ["source_span_id"])
    op.create_table(
        "mechanism_claims",
        sa.Column("mechanism_claim_id", sa.String(length=128), primary_key=True),
        sa.Column("source_node", sa.JSON(), nullable=False),
        sa.Column("target_node", sa.JSON(), nullable=False),
        sa.Column("relation_type", sa.String(length=128), nullable=False),
        sa.Column("effect_sign", sa.String(length=64), nullable=False),
        sa.Column("qualitative_strength", sa.String(), nullable=True),
        sa.Column("condition_set_id", sa.String(length=128), nullable=True),
        sa.Column("spatial_location", sa.String(), nullable=True),
        sa.Column("time_stage", sa.String(), nullable=True),
        sa.Column("scale", sa.String(), nullable=True),
        sa.Column("supporting_evidence_ids", sa.JSON(), nullable=False),
        sa.Column("alternative_explanations", sa.JSON(), nullable=False),
        sa.Column("hidden_variables", sa.JSON(), nullable=False),
        sa.Column("source_claim_ids", sa.JSON(), nullable=False),
        sa.Column("source_span_ids", sa.JSON(), nullable=False),
        sa.Column("extraction_confidence", sa.Float(), nullable=False),
        sa.Column("evidence_confidence", sa.Float(), nullable=False),
        sa.Column("causal_confidence", sa.Float(), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("mechanism_claims")
    op.drop_index("ix_evidence_records_source_span_id", table_name="evidence_records")
    op.drop_table("evidence_records")
    op.drop_index("ix_atomic_claims_work_family_id", table_name="atomic_claims")
    op.drop_index("ix_atomic_claims_source_span_id", table_name="atomic_claims")
    op.drop_index("ix_atomic_claims_paper_id", table_name="atomic_claims")
    op.drop_table("atomic_claims")
    op.drop_index("ix_source_spans_work_family_id", table_name="source_spans")
    op.drop_index("ix_source_spans_snapshot_id", table_name="source_spans")
    op.drop_index("ix_source_spans_paper_id", table_name="source_spans")
    op.drop_table("source_spans")
    op.drop_index("ix_papers_work_family_id", table_name="papers")
    op.drop_table("papers")
    op.drop_table("work_families")
