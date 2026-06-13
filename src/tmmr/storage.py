from __future__ import annotations

from collections.abc import Iterable
from datetime import date
from typing import Any, Literal, cast

from sqlalchemy import JSON, Boolean, Date, DateTime, Float, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from tmmr.schemas import (
    AtomicClaim,
    CanonicalSectionType,
    ClaimType,
    PaperRecord,
    SourceDocumentType,
    SourceSpan,
    WorkFamily,
)


class Base(DeclarativeBase):
    pass


class WorkFamilyRow(Base):
    __tablename__ = "work_families"

    work_family_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    canonical_title: Mapped[str] = mapped_column(String(1024), nullable=False)
    first_public_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    first_public_date_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    audit_status: Mapped[str] = mapped_column(String(64), nullable=False)


class PaperRecordRow(Base):
    __tablename__ = "papers"

    paper_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    work_family_id: Mapped[str] = mapped_column(
        ForeignKey("work_families.work_family_id"), nullable=False, index=True
    )
    doi: Mapped[str | None] = mapped_column(String(512), nullable=True)
    title: Mapped[str] = mapped_column(String(1024), nullable=False)
    abstract: Mapped[str | None] = mapped_column(String, nullable=True)
    venue: Mapped[str | None] = mapped_column(String(512), nullable=True)
    publication_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    openalex_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    arxiv_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    public_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False)


class SourceSpanRow(Base):
    __tablename__ = "source_spans"

    source_span_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.paper_id"), nullable=False, index=True)
    work_family_id: Mapped[str] = mapped_column(
        ForeignKey("work_families.work_family_id"), nullable=False, index=True
    )
    section_id: Mapped[str] = mapped_column(String(128), nullable=False)
    snapshot_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    canonical_section_type: Mapped[str] = mapped_column(String(64), nullable=False)
    text: Mapped[str] = mapped_column(String, nullable=False)
    char_start: Mapped[int] = mapped_column(Integer, nullable=False)
    char_end: Mapped[int] = mapped_column(Integer, nullable=False)
    span_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    source_document_type: Mapped[str] = mapped_column(String(64), nullable=False)
    source_path: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    source_artifact_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    intermediate_artifact_path: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    intermediate_artifact_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    extraction_artifact_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    parser_name: Mapped[str] = mapped_column(String(128), nullable=False)
    parser_version: Mapped[str] = mapped_column(String(64), nullable=False)
    normalizer_version: Mapped[str] = mapped_column(String(64), nullable=False)
    cutoff_visible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False)


class AtomicClaimRow(Base):
    __tablename__ = "atomic_claims"

    claim_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_span_id: Mapped[str] = mapped_column(
        ForeignKey("source_spans.source_span_id"), nullable=False, index=True
    )
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.paper_id"), nullable=False, index=True)
    work_family_id: Mapped[str] = mapped_column(
        ForeignKey("work_families.work_family_id"), nullable=False, index=True
    )
    claim_type: Mapped[str] = mapped_column(String(64), nullable=False)
    claim_text: Mapped[str] = mapped_column(String, nullable=False)
    claim_origin: Mapped[str] = mapped_column(String(64), nullable=False)
    subject_text: Mapped[str] = mapped_column(String, nullable=False)
    relation_text: Mapped[str] = mapped_column(String, nullable=False)
    object_text: Mapped[str] = mapped_column(String, nullable=False)
    extraction_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    cutoff_visible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False)


class EvidenceRecordRow(Base):
    __tablename__ = "evidence_records"

    evidence_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_span_id: Mapped[str] = mapped_column(
        ForeignKey("source_spans.source_span_id"), nullable=False, index=True
    )
    evidence_type: Mapped[str] = mapped_column(String(128), nullable=False)
    method: Mapped[str | None] = mapped_column(String, nullable=True)
    observed_signal: Mapped[str] = mapped_column(String, nullable=False)
    measured_quantity: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    sample_context: Mapped[str | None] = mapped_column(String, nullable=True)
    evidence_confidence: Mapped[float] = mapped_column(Float, nullable=False)


class MechanismClaimRow(Base):
    __tablename__ = "mechanism_claims"

    mechanism_claim_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_node: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    target_node: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    relation_type: Mapped[str] = mapped_column(String(128), nullable=False)
    effect_sign: Mapped[str] = mapped_column(String(64), nullable=False)
    qualitative_strength: Mapped[str | None] = mapped_column(String, nullable=True)
    condition_set_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    spatial_location: Mapped[str | None] = mapped_column(String, nullable=True)
    time_stage: Mapped[str | None] = mapped_column(String, nullable=True)
    scale: Mapped[str | None] = mapped_column(String, nullable=True)
    supporting_evidence_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    alternative_explanations: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    hidden_variables: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    source_claim_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    source_span_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    extraction_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    evidence_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    causal_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False)


def create_session_factory(database_url: str) -> sessionmaker[Session]:
    engine = create_engine(database_url, future=True)
    return sessionmaker(bind=engine, expire_on_commit=False, class_=Session)


def create_all_tables(session: Session) -> None:
    Base.metadata.create_all(session.get_bind())


class WorkFamilyRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, family: WorkFamily) -> None:
        self._session.merge(
            WorkFamilyRow(
                work_family_id=family.work_family_id,
                canonical_title=family.canonical_title,
                first_public_date=family.first_public_date,
                first_public_date_confidence=family.first_public_date_confidence,
                audit_status=family.audit_status,
            )
        )

    def get(self, work_family_id: str) -> WorkFamily | None:
        row = self._session.get(WorkFamilyRow, work_family_id)
        if row is None:
            return None
        return WorkFamily(
            work_family_id=row.work_family_id,
            canonical_title=row.canonical_title,
            first_public_date=row.first_public_date,
            first_public_date_confidence=row.first_public_date_confidence,
            audit_status=cast(Literal["ok", "audit_required", "blocked"], row.audit_status),
        )


class PaperRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, paper: PaperRecord) -> None:
        self._session.merge(
            PaperRecordRow(
                paper_id=paper.paper_id,
                work_family_id=paper.work_family_id,
                doi=paper.doi,
                title=paper.title,
                abstract=paper.abstract,
                venue=paper.venue,
                publication_year=paper.publication_year,
                openalex_id=paper.openalex_id,
                arxiv_id=paper.arxiv_id,
                public_date=paper.public_date,
                created_at=paper.created_at,
            )
        )

    def get(self, paper_id: str) -> PaperRecord | None:
        row = self._session.get(PaperRecordRow, paper_id)
        if row is None:
            return None
        return PaperRecord(
            paper_id=row.paper_id,
            work_family_id=row.work_family_id,
            doi=row.doi,
            title=row.title,
            abstract=row.abstract,
            venue=row.venue,
            publication_year=row.publication_year,
            openalex_id=row.openalex_id,
            arxiv_id=row.arxiv_id,
            public_date=row.public_date,
            created_at=row.created_at,
        )


class SourceSpanRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, span: SourceSpan) -> None:
        self._session.merge(
            SourceSpanRow(
                source_span_id=span.source_span_id,
                paper_id=span.paper_id,
                work_family_id=span.work_family_id,
                section_id=span.section_id,
                snapshot_id=span.snapshot_id,
                canonical_section_type=span.canonical_section_type,
                text=span.text,
                char_start=span.char_start,
                char_end=span.char_end,
                span_hash=span.span_hash,
                source_document_type=span.source_document_type,
                source_path=span.source_path,
                source_artifact_hash=span.source_artifact_hash,
                intermediate_artifact_path=span.intermediate_artifact_path,
                intermediate_artifact_hash=span.intermediate_artifact_hash,
                extraction_artifact_id=span.extraction_artifact_id,
                parser_name=span.parser_name,
                parser_version=span.parser_version,
                normalizer_version=span.normalizer_version,
                cutoff_visible=span.cutoff_visible,
                created_at=span.created_at,
            )
        )

    def get(self, source_span_id: str) -> SourceSpan | None:
        row = self._session.get(SourceSpanRow, source_span_id)
        if row is None:
            return None
        return _span_from_row(row)

    def list_by_snapshot(self, snapshot_id: str) -> list[SourceSpan]:
        rows = (
            self._session.query(SourceSpanRow)
            .filter(SourceSpanRow.snapshot_id == snapshot_id)
            .order_by(SourceSpanRow.source_span_id)
            .all()
        )
        return [_span_from_row(row) for row in rows]


class AtomicClaimRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, claim: AtomicClaim) -> None:
        self._session.merge(
            AtomicClaimRow(
                claim_id=claim.claim_id,
                source_span_id=claim.source_span_id,
                paper_id=claim.paper_id,
                work_family_id=claim.work_family_id,
                claim_type=claim.claim_type,
                claim_text=claim.claim_text,
                claim_origin=claim.claim_origin,
                subject_text=claim.subject_text,
                relation_text=claim.relation_text,
                object_text=claim.object_text,
                extraction_confidence=claim.extraction_confidence,
                cutoff_visible=claim.cutoff_visible,
                status=claim.status,
            )
        )

    def get(self, claim_id: str) -> AtomicClaim | None:
        row = self._session.get(AtomicClaimRow, claim_id)
        if row is None:
            return None
        return _claim_from_row(row)

    def list_by_span_ids(self, source_span_ids: Iterable[str]) -> list[AtomicClaim]:
        ids = list(source_span_ids)
        if not ids:
            return []
        rows = (
            self._session.query(AtomicClaimRow)
            .filter(AtomicClaimRow.source_span_id.in_(ids))
            .order_by(AtomicClaimRow.claim_id)
            .all()
        )
        return [_claim_from_row(row) for row in rows]


def _span_from_row(row: SourceSpanRow) -> SourceSpan:
    return SourceSpan(
        source_span_id=row.source_span_id,
        paper_id=row.paper_id,
        work_family_id=row.work_family_id,
        section_id=row.section_id,
        snapshot_id=row.snapshot_id,
        canonical_section_type=cast(CanonicalSectionType, row.canonical_section_type),
        text=row.text,
        char_start=row.char_start,
        char_end=row.char_end,
        span_hash=row.span_hash,
        source_document_type=cast(SourceDocumentType, row.source_document_type),
        source_path=row.source_path,
        source_artifact_hash=row.source_artifact_hash,
        intermediate_artifact_path=row.intermediate_artifact_path,
        intermediate_artifact_hash=row.intermediate_artifact_hash,
        extraction_artifact_id=row.extraction_artifact_id,
        parser_name=row.parser_name,
        parser_version=row.parser_version,
        normalizer_version=row.normalizer_version,
        cutoff_visible=row.cutoff_visible,
        created_at=row.created_at,
    )


def _claim_from_row(row: AtomicClaimRow) -> AtomicClaim:
    return AtomicClaim(
        claim_id=row.claim_id,
        source_span_id=row.source_span_id,
        paper_id=row.paper_id,
        work_family_id=row.work_family_id,
        claim_type=cast(ClaimType, row.claim_type),
        claim_text=row.claim_text,
        claim_origin=cast(Literal["author", "extractor", "curator"], row.claim_origin),
        subject_text=row.subject_text,
        relation_text=row.relation_text,
        object_text=row.object_text,
        extraction_confidence=row.extraction_confidence,
        cutoff_visible=row.cutoff_visible,
        status=cast(Literal["active", "merged", "conflicting", "retracted"], row.status),
    )
