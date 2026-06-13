from __future__ import annotations

from datetime import date

from tmmr.idea_generation import IdeaFactoryGraph
from tmmr.retrieval import RetrievalCorpus, RetrievalGateway
from tmmr.schemas import AtomicClaim, IdeaHook, MechanismClaim, MechanismNodeRef, RetrievalRequest
from tmmr.schemas import SourceSpan, WorkFamily


def test_fake_idea_factory_generates_valid_idea_cards_through_gateway() -> None:
    family = WorkFamily(
        work_family_id="wf1",
        canonical_title="Passivation family",
        first_public_date=date(2020, 1, 1),
    )
    span = SourceSpan(
        source_span_id="s1",
        paper_id="p1",
        work_family_id="wf1",
        section_id="sec1",
        snapshot_id="snap-2020",
        canonical_section_type="abstract",
        text="Passivation suppresses interfacial recombination.",
        char_start=0,
        char_end=48,
        span_hash="hash-s1",
        source_document_type="plain_text",
        cutoff_visible=True,
    )
    claim = AtomicClaim(
        claim_id="c1",
        source_span_id="s1",
        paper_id="p1",
        work_family_id="wf1",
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
            label="interfacial recombination",
        ),
        relation_type="suppresses",
        source_claim_ids=["c1"],
        source_span_ids=["s1"],
        extraction_confidence=0.8,
        evidence_confidence=0.6,
        causal_confidence=0.7,
    )
    hook = IdeaHook(
        idea_hook_id="h1",
        domain="perovskite solar cells",
        problem_text="Interfacial recombination remains a stability loss.",
        opportunity_text="Transfer passivation to buried interfaces.",
        source_claim_ids=["c1"],
        mechanism_claim_ids=["m1"],
        source_span_ids=["s1"],
        cutoff_year=2020,
    )
    gateway = RetrievalGateway(
        RetrievalCorpus(
            work_families={"wf1": family},
            source_spans={"s1": span},
            atomic_claims={"c1": claim},
            mechanism_claims={"m1": mechanism},
            idea_hooks={"h1": hook},
        )
    )
    request = RetrievalRequest(
        run_id="run1",
        requester_agent_role="idea_generator",
        cutoff_year=2020,
        cutoff_date=date(2020, 12, 31),
        corpus_snapshot_id="snap-2020",
        query_type="idea_hooks",
        query_text="passivation",
        max_results=3,
    )

    cards = IdeaFactoryGraph(gateway).run(request)

    assert len(cards) == 1
    assert cards[0].supporting_claim_ids == ["c1"]
    assert cards[0].supporting_mechanism_claim_ids == ["m1"]
    assert cards[0].evidence_basis
    assert cards[0].controls
    assert cards[0].risks
    assert cards[0].generation_operators == [
        "tradeoff_splitter",
        "functional_equivalent",
        "location_transfer",
    ]
    assert cards[0].review_status == "validated"
    assert [entry.query_type for entry in gateway.retrieval_logs] == ["idea_hooks"]
