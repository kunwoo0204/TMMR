from __future__ import annotations

import pytest

from tmmr.extraction import (
    ClaimExtractionAgent,
    EvidenceExtractionAgent,
    InstructorStructuredExtractionBackend,
    MechanismClaimDraftAgent,
)
from tmmr.schemas import SourceSpan


def _span(source_span_id: str, text: str) -> SourceSpan:
    return SourceSpan(
        source_span_id=source_span_id,
        paper_id="p1",
        work_family_id="wf1",
        section_id=f"section-{source_span_id}",
        snapshot_id="snap-2020",
        canonical_section_type="abstract",
        text=text,
        char_start=0,
        char_end=len(text),
        span_hash=f"hash-{source_span_id}",
        source_document_type="plain_text",
        cutoff_visible=True,
    )


def test_fake_claim_extraction_preserves_source_span_ids() -> None:
    spans = [_span("s1", "Passivation suppresses interfacial recombination.")]

    claims = ClaimExtractionAgent().extract(spans)

    assert claims[0].source_span_id == "s1"
    assert claims[0].claim_type == "mechanism_claim"


def test_author_claim_is_not_promoted_to_direct_evidence() -> None:
    span = _span("s1", "Authors conclude passivation suppresses recombination.")

    records = EvidenceExtractionAgent().extract([span])

    assert records[0].source_span_id == "s1"
    assert records[0].evidence_type == "author_claim_only"
    assert records[0].method is None


def test_method_and_numeric_result_become_direct_evidence() -> None:
    span = _span("s1", "TRPL measured lifetime increased to 120 ns after passivation.")

    records = EvidenceExtractionAgent().extract([span])

    assert records[0].evidence_type == "direct_measurement"
    assert records[0].measured_quantity == {"reported_value": "120 ns"}


def test_mechanism_draft_does_not_use_evidence_nodes_as_endpoints() -> None:
    span = _span("s1", "Passivation suppresses trap-mediated recombination.")
    claims = ClaimExtractionAgent().extract([span])
    evidence = EvidenceExtractionAgent().extract([span])

    mechanisms = MechanismClaimDraftAgent().extract(claims, evidence)

    assert mechanisms[0].source_span_ids == ["s1"]
    assert mechanisms[0].source_node.node_type != "EvidenceNode"
    assert mechanisms[0].target_node.node_type != "EvidenceNode"


def test_instructor_wrapper_requires_explicit_client_and_fake_mode_is_default() -> None:
    span = _span("s1", "Passivation suppresses recombination.")

    assert ClaimExtractionAgent().extract([span])
    with pytest.raises(RuntimeError, match="fake mode is default"):
        InstructorStructuredExtractionBackend().extract_claims([span])
