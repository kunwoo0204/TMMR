from __future__ import annotations

from datetime import date
from alembic import command
from alembic.config import Config

from tmmr.schemas import AtomicClaim, PaperRecord, SourceSpan, WorkFamily
from tmmr.storage import (
    AtomicClaimRepository,
    PaperRepository,
    SourceSpanRepository,
    WorkFamilyRepository,
    create_all_tables,
    create_session_factory,
)


def test_repository_roundtrip_work_family_paper_span_claim() -> None:
    session_factory = create_session_factory("sqlite:///:memory:")
    with session_factory() as session:
        create_all_tables(session)
        families = WorkFamilyRepository(session)
        papers = PaperRepository(session)
        spans = SourceSpanRepository(session)
        claims = AtomicClaimRepository(session)

        families.add(
            WorkFamily(
                work_family_id="wf1",
                canonical_title="Defect passivation for stable perovskites",
                first_public_date=date(2020, 5, 1),
            )
        )
        papers.add(
            PaperRecord(
                paper_id="p1",
                work_family_id="wf1",
                title="Defect passivation for stable perovskites",
                publication_year=2020,
                public_date=date(2020, 5, 1),
            )
        )
        spans.add(
            SourceSpan(
                source_span_id="s1",
                paper_id="p1",
                work_family_id="wf1",
                section_id="sec1",
                snapshot_id="snap-2020",
                canonical_section_type="abstract",
                text="Lewis-base additives suppress trap-mediated recombination.",
                char_start=0,
                char_end=57,
                span_hash="spanhash",
                source_document_type="plain_text",
                cutoff_visible=True,
            )
        )
        claims.add(
            AtomicClaim(
                claim_id="c1",
                source_span_id="s1",
                paper_id="p1",
                work_family_id="wf1",
                claim_type="mechanism_claim",
                claim_text="Lewis-base additives suppress trap-mediated recombination.",
                subject_text="Lewis-base additives",
                relation_text="suppress",
                object_text="trap-mediated recombination",
                extraction_confidence=0.9,
                cutoff_visible=True,
            )
        )
        session.commit()

        assert families.get("wf1") is not None
        assert papers.get("p1") is not None
        assert spans.get("s1") is not None
        assert claims.get("c1") is not None
        assert claims.list_by_span_ids(["s1"])[0].source_span_id == "s1"


def test_alembic_upgrade_head_with_sqlite_database(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")

    config = Config("alembic.ini")
    command.upgrade(config, "head")
