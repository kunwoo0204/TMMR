from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from tmmr.schemas import (
    AtomicClaim,
    CorpusSnapshot,
    EvidenceRecord,
    MechanismClaim,
    MechanismNodeRef,
    RetrievalRequest,
    SourceSpan,
)


def test_atomic_claim_requires_source_span_id() -> None:
    with pytest.raises(ValidationError):
        AtomicClaim(
            claim_id="c1",
            paper_id="p1",
            work_family_id="wf1",
            claim_type="mechanism_claim",
            claim_text="Passivation suppresses recombination.",
            subject_text="Passivation",
            relation_text="suppresses",
            object_text="recombination",
            extraction_confidence=0.8,
            cutoff_visible=True,
        )


def test_evidence_record_requires_source_span_id() -> None:
    with pytest.raises(ValidationError):
        EvidenceRecord(
            evidence_id="e1",
            evidence_type="direct_measurement",
            observed_signal="TRPL lifetime increased",
            evidence_confidence=0.9,
        )


def test_mechanism_claim_rejects_evidence_endpoint() -> None:
    with pytest.raises(ValidationError):
        MechanismClaim(
            mechanism_claim_id="m1",
            source_node=MechanismNodeRef(
                node_id="evidence:trpl",
                node_type="EvidenceNode",
                label="TRPL lifetime increase",
            ),
            target_node=MechanismNodeRef(
                node_id="property:voc",
                node_type="Property",
                label="open-circuit voltage",
            ),
            relation_type="increases",
            source_claim_ids=["c1"],
            source_span_ids=["s1"],
            extraction_confidence=0.7,
            evidence_confidence=0.6,
            causal_confidence=0.5,
        )


def test_retrieval_request_requires_cutoff_metadata() -> None:
    with pytest.raises(ValidationError):
        RetrievalRequest(
            run_id="r1",
            requester_agent_role="idea_generator",
            query_type="source_spans",
            corpus_snapshot_id="snap-2020",
            max_results=5,
        )


def test_source_span_rejects_raw_pdf_source() -> None:
    with pytest.raises(ValidationError):
        SourceSpan(
            source_span_id="s1",
            paper_id="p1",
            work_family_id="wf1",
            section_id="sec1",
            snapshot_id="snap-2020",
            canonical_section_type="abstract",
            text="A bounded source span.",
            char_start=0,
            char_end=22,
            span_hash="hash",
            source_document_type="pdf_text_layer",
            cutoff_visible=True,
        )


def test_corpus_snapshot_cutoff_year_matches_date() -> None:
    with pytest.raises(ValidationError):
        CorpusSnapshot(
            snapshot_id="snap-2020",
            domain="perovskite solar cells",
            cutoff_year=2020,
            cutoff_date=date(2021, 12, 31),
            build_version="v1",
        )
