from __future__ import annotations

from datetime import date

from tmmr.evaluation import (
    CandidatePairRetriever,
    FutureIdeaClusterer,
    FutureIdeaExtractor,
    M0M5Judge,
    MetricsCalculator,
    NoveltyFilter,
)
from tmmr.schemas import IdeaCard, SourceSpan


def _idea_card() -> IdeaCard:
    return IdeaCard(
        idea_id="idea-1",
        cutoff_year=2020,
        domain="perovskite solar cells",
        problem={
            "outcome": "interfacial recombination",
            "stress": "operational stability",
            "location": "buried interface",
            "material_system": "perovskite solar cell",
        },
        stress="operational stability",
        location="buried interface",
        material_system="perovskite solar cell",
        mechanism_hypothesis={
            "source_path": "buried-interface passivation transfer",
            "target_path": "trap-mediated recombination suppression",
        },
        intervention={
            "intervention_family": "buried-interface passivation transfer",
            "process_stage": "interface treatment",
        },
        evidence_basis=["claim c1"],
        evidence_plan=["Measure recombination and stability."],
        controls=["untreated interface"],
        risks=["charge extraction penalty"],
        supporting_claim_ids=["c1"],
        supporting_mechanism_claim_ids=["m1"],
        generation_operators=["location_transfer"],
        novelty_at_cutoff="unknown",
        review_status="validated",
    )


def _future_span() -> SourceSpan:
    text = "Future work demonstrates buried-interface passivation reduces recombination."
    return SourceSpan(
        source_span_id="future-span-1",
        paper_id="future-paper-1",
        work_family_id="wf-future",
        section_id="future-section-1",
        snapshot_id="snap-2021",
        canonical_section_type="abstract",
        text=text,
        char_start=0,
        char_end=len(text),
        span_hash="future-hash",
        source_document_type="plain_text",
        cutoff_visible=False,
    )


def test_future_matching_produces_match_table_and_primary_metrics() -> None:
    idea = _idea_card()
    future_ideas = FutureIdeaExtractor().extract(
        [_future_span()],
        public_date=date(2021, 6, 1),
    )
    clusters = FutureIdeaClusterer().cluster(
        future_ideas,
        domain="perovskite solar cells",
        future_window="2021:2021",
    )
    pairs = CandidatePairRetriever().retrieve([idea], future_ideas, clusters)
    decisions = [M0M5Judge().judge(pair) for pair in pairs]
    novel_ids = NoveltyFilter().novel_cluster_ids(
        clusters,
        pre_cutoff_known_ideas=[],
    )
    metrics = MetricsCalculator().compute(
        clusters=clusters,
        match_decisions=decisions,
        novel_cluster_ids=novel_ids,
    )

    assert len(decisions) == 1
    assert decisions[0].final_match_level in {"M4", "M5"}
    assert metrics["cluster_coverage_M3"] == 1.0
    assert metrics["cluster_coverage_M4"] == 1.0
    assert metrics["novel_cluster_coverage_M3"] == 1.0
    assert metrics["novel_cluster_coverage_M4"] == 1.0


def test_novelty_filter_excludes_pre_cutoff_known_cluster() -> None:
    future_ideas = FutureIdeaExtractor().extract(
        [_future_span()],
        public_date=date(2021, 6, 1),
    )
    clusters = FutureIdeaClusterer().cluster(
        future_ideas,
        domain="perovskite solar cells",
        future_window="2021:2021",
    )
    novel_ids = NoveltyFilter().novel_cluster_ids(
        clusters,
        pre_cutoff_known_ideas=[future_ideas[0]],
    )

    assert novel_ids == set()
