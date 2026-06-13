from __future__ import annotations

from datetime import date
from typing import Literal

import pytest

from tmmr.retrieval import RetrievalAccessError, RetrievalCorpus, RetrievalGateway
from tmmr.schemas import (
    AtomicClaim,
    IdeaHook,
    MechanismClaim,
    MechanismNodeRef,
    RetrievalRequest,
    SourceSpan,
    WorkFamily,
)

TestRole = Literal["idea_generator", "evaluator"]
TestQueryType = Literal[
    "source_spans",
    "atomic_claims",
    "mechanism_claims",
    "idea_hooks",
    "context_capsule",
]


def _request(
    *,
    role: TestRole = "idea_generator",
    query_type: TestQueryType = "source_spans",
    evaluation_mode: bool = False,
) -> RetrievalRequest:
    return RetrievalRequest(
        run_id="run1",
        requester_agent_role=role,
        cutoff_year=2020,
        cutoff_date=date(2020, 12, 31),
        corpus_snapshot_id="snap-2020",
        query_type=query_type,
        query_text="passivation",
        max_results=10,
        evaluation_mode=evaluation_mode,
    )


def _span(source_span_id: str, work_family_id: str, *, cutoff_visible: bool) -> SourceSpan:
    return SourceSpan(
        source_span_id=source_span_id,
        paper_id=f"paper-{source_span_id}",
        work_family_id=work_family_id,
        section_id=f"section-{source_span_id}",
        snapshot_id="snap-2020",
        canonical_section_type="abstract",
        text="Passivation suppresses interfacial recombination.",
        char_start=0,
        char_end=47,
        span_hash=f"hash-{source_span_id}",
        source_document_type="plain_text",
        cutoff_visible=cutoff_visible,
    )


def test_generation_role_cannot_access_future_source_spans() -> None:
    corpus = RetrievalCorpus(
        work_families={
            "wf-future": WorkFamily(
                work_family_id="wf-future",
                canonical_title="Future paper",
                first_public_date=date(2021, 1, 5),
            )
        },
        source_spans={"s-future": _span("s-future", "wf-future", cutoff_visible=False)},
    )

    gateway = RetrievalGateway(corpus)
    results = gateway.query_source_spans(_request())

    assert results == []
    assert gateway.retrieval_logs[-1].blocked_ids == ("s-future",)


def test_evaluator_can_access_future_spans_only_in_evaluation_mode() -> None:
    corpus = RetrievalCorpus(
        work_families={
            "wf-future": WorkFamily(
                work_family_id="wf-future",
                canonical_title="Future paper",
                first_public_date=date(2021, 1, 5),
            )
        },
        source_spans={"s-future": _span("s-future", "wf-future", cutoff_visible=False)},
    )

    gateway = RetrievalGateway(corpus)

    assert gateway.query_source_spans(_request(role="evaluator")) == []
    results = gateway.query_source_spans(_request(role="evaluator", evaluation_mode=True))

    assert results[0].result_id == "s-future"
    assert results[0].cutoff_visible is False
    assert results[0].visibility_proof["evaluation_mode"] is True
    assert results[0].visibility_proof["future_target"] is True


def test_missing_cutoff_metadata_fails_closed() -> None:
    corpus = RetrievalCorpus(
        work_families={
            "wf-missing": WorkFamily(
                work_family_id="wf-missing",
                canonical_title="Missing metadata",
                first_public_date=None,
            )
        },
        source_spans={"s1": _span("s1", "wf-missing", cutoff_visible=True)},
    )

    assert RetrievalGateway(corpus).query_source_spans(_request()) == []


def test_results_include_visibility_proof_for_claims_hooks_and_mechanisms() -> None:
    span = _span("s-visible", "wf-visible", cutoff_visible=True)
    claim = AtomicClaim(
        claim_id="c1",
        source_span_id=span.source_span_id,
        paper_id=span.paper_id,
        work_family_id=span.work_family_id,
        claim_type="mechanism_claim",
        claim_text="Passivation suppresses interfacial recombination.",
        subject_text="Passivation",
        relation_text="suppresses",
        object_text="interfacial recombination",
        extraction_confidence=0.9,
        cutoff_visible=True,
    )
    mechanism = MechanismClaim(
        mechanism_claim_id="m1",
        source_node=MechanismNodeRef(
            node_id="intervention:passivation",
            node_type="Intervention",
            label="passivation",
        ),
        target_node=MechanismNodeRef(
            node_id="mechanism:recombination",
            node_type="Mechanism",
            label="recombination",
        ),
        relation_type="suppresses",
        source_claim_ids=[claim.claim_id],
        source_span_ids=[span.source_span_id],
        extraction_confidence=0.9,
        evidence_confidence=0.7,
        causal_confidence=0.7,
    )
    hook = IdeaHook(
        idea_hook_id="h1",
        domain="perovskite solar cells",
        problem_text="Passivation remains location-specific.",
        opportunity_text="Test buried-interface passivation transfer.",
        source_claim_ids=[claim.claim_id],
        mechanism_claim_ids=[mechanism.mechanism_claim_id],
        source_span_ids=[span.source_span_id],
        cutoff_year=2020,
    )
    corpus = RetrievalCorpus(
        work_families={
            "wf-visible": WorkFamily(
                work_family_id="wf-visible",
                canonical_title="Visible paper",
                first_public_date=date(2020, 1, 5),
            )
        },
        source_spans={span.source_span_id: span},
        atomic_claims={claim.claim_id: claim},
        mechanism_claims={mechanism.mechanism_claim_id: mechanism},
        idea_hooks={hook.idea_hook_id: hook},
    )
    gateway = RetrievalGateway(corpus)

    assert gateway.query_atomic_claims(_request(query_type="atomic_claims"))[0].visibility_proof
    assert gateway.query_mechanism_claims(_request(query_type="mechanism_claims"))[
        0
    ].visibility_proof
    assert gateway.query_idea_hooks(_request(query_type="idea_hooks"))[0].visibility_proof


def test_non_evaluator_cannot_enable_evaluation_mode() -> None:
    with pytest.raises(RetrievalAccessError):
        RetrievalGateway(RetrievalCorpus()).query_source_spans(
            _request(role="idea_generator", evaluation_mode=True)
        )
