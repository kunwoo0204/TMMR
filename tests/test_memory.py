from __future__ import annotations

from tmmr.memory import (
    ClaimMergeService,
    IdeaHookGenerator,
    MarkdownWikiViewGenerator,
    MechanismClaimStore,
)
from tmmr.schemas import AtomicClaim, MechanismClaim, MechanismNodeRef


def _claim(
    claim_id: str,
    *,
    subject: str = "Passivation",
    relation: str = "suppresses",
    obj: str = "recombination",
) -> AtomicClaim:
    return AtomicClaim(
        claim_id=claim_id,
        source_span_id=f"span-{claim_id}",
        paper_id="paper-1",
        work_family_id="wf1",
        claim_type="mechanism_claim",
        claim_text=f"{subject} {relation} {obj}.",
        subject_text=subject,
        relation_text=relation,
        object_text=obj,
        extraction_confidence=0.8,
        cutoff_visible=True,
    )


def _mechanism(claim: AtomicClaim) -> MechanismClaim:
    return MechanismClaim(
        mechanism_claim_id="m1",
        source_node=MechanismNodeRef(
            node_id="intervention:passivation",
            node_type="Intervention",
            label=claim.subject_text,
        ),
        target_node=MechanismNodeRef(
            node_id="mechanism:recombination",
            node_type="Mechanism",
            label=claim.object_text,
        ),
        relation_type="suppresses",
        spatial_location="buried interface",
        source_claim_ids=[claim.claim_id],
        source_span_ids=[claim.source_span_id],
        extraction_confidence=0.8,
        evidence_confidence=0.6,
        causal_confidence=0.7,
    )


def test_duplicate_claims_can_be_merged() -> None:
    claim = _claim("c1")
    duplicate = _claim("c2")

    result = ClaimMergeService().merge([claim, duplicate])

    assert [item.claim_id for item in result.active_claims] == ["c1"]
    assert result.merged_claims[0].claim_id == "c2"
    assert result.merged_claims[0].status == "merged"


def test_conflicting_claims_are_preserved_not_overwritten() -> None:
    claim = _claim("c1", obj="recombination")
    conflict = _claim("c2", obj="ion migration")

    result = ClaimMergeService().merge([claim, conflict])

    assert {item.claim_id for item in result.active_claims} == {"c1", "c2"}
    assert {item.claim_id for item in result.conflicting_claims} == {"c1", "c2"}
    assert all(item.status == "conflicting" for item in result.conflicting_claims)


def test_mechanism_store_lists_by_source_claim() -> None:
    claim = _claim("c1")
    mechanism = _mechanism(claim)
    store = MechanismClaimStore()

    store.upsert(mechanism)

    assert store.list_by_claim_id("c1") == [mechanism]


def test_wiki_view_includes_claim_and_source_span_ids() -> None:
    claim = _claim("c1")
    mechanism = _mechanism(claim)

    page = MarkdownWikiViewGenerator().generate(
        title="Recombination",
        page_type="mechanism",
        claims=[claim],
        mechanism_claims=[mechanism],
        run_id="run1",
    )

    text = "\n".join(paragraph.markdown_text for paragraph in page.paragraphs)
    assert "claim_id: c1" in text
    assert "source_span_id: span-c1" in text


def test_idea_hooks_link_to_source_claims_and_mechanisms() -> None:
    claim = _claim("c1")
    mechanism = _mechanism(claim)

    hooks = IdeaHookGenerator().generate(
        domain="perovskite solar cells",
        cutoff_year=2020,
        claims=[claim],
        mechanism_claims=[mechanism],
        run_id="run1",
    )

    assert hooks[0].source_claim_ids == ["c1"]
    assert hooks[0].mechanism_claim_ids == ["m1"]
    assert hooks[0].source_span_ids == ["span-c1"]
