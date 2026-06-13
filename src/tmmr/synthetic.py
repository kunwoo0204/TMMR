from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from tmmr.evaluation import (
    CandidatePairRetriever,
    FutureIdeaClusterer,
    FutureIdeaExtractor,
    M0M5Judge,
    MetricsCalculator,
    NoveltyFilter,
)
from tmmr.extraction import ClaimExtractionAgent, EvidenceExtractionAgent, MechanismClaimDraftAgent
from tmmr.idea_generation import IdeaFactoryGraph
from tmmr.memory import ClaimMergeService, IdeaHookGenerator, MechanismClaimStore
from tmmr.retrieval import RetrievalCorpus, RetrievalGateway
from tmmr.schemas import (
    AtomicClaim,
    FutureIdeaCluster,
    FutureIdeaObject,
    IdeaCard,
    IdeaHook,
    MatchDecision,
    MechanismClaim,
    RetrievalRequest,
    RunManifest,
    SourceSpan,
    WorkFamily,
)
from tmmr.workflows import WorkflowContext, build_run_manifest


@dataclass(frozen=True)
class SyntheticPaperRecord:
    paper_id: str
    work_family_id: str
    title: str
    public_date: date
    split: str
    text: str


@dataclass(frozen=True)
class SyntheticRunArtifacts:
    run_manifest: RunManifest
    source_spans: list[SourceSpan]
    claims: list[AtomicClaim]
    mechanism_claims: list[MechanismClaim]
    idea_hooks: list[IdeaHook]
    idea_cards: list[IdeaCard]
    future_idea_objects: list[FutureIdeaObject]
    future_idea_clusters: list[FutureIdeaCluster]
    match_decisions: list[MatchDecision]
    metrics: dict[str, float]


def run_synthetic_vertical_slice(
    *,
    fixture_dir: Path,
    cutoff_year: int,
    future_window: str,
    output_dir: Path,
) -> SyntheticRunArtifacts:
    records = _load_fixture_records(fixture_dir)
    cutoff_date = date(cutoff_year, 12, 31)
    visible_records = [record for record in records if record.public_date <= cutoff_date]
    future_records = [record for record in records if record.public_date > cutoff_date]
    if len(visible_records) < 20 or len(future_records) < 5:
        raise ValueError("synthetic fixture must include at least 20 visible and 5 future records")

    visible_families = _families(visible_records)
    future_families = _families(future_records)
    visible_spans = [_span_from_record(record, "synthetic_psc_2020", cutoff_visible=True) for record in visible_records]
    future_spans = [_span_from_record(record, "synthetic_psc_2021", cutoff_visible=False) for record in future_records]

    claims = ClaimExtractionAgent().extract(visible_spans)
    evidence_records = EvidenceExtractionAgent().extract(visible_spans)
    mechanism_claims = MechanismClaimDraftAgent().extract(claims, evidence_records)
    merge_result = ClaimMergeService().merge(claims)

    mechanism_store = MechanismClaimStore()
    for mechanism in mechanism_claims:
        mechanism_store.upsert(mechanism)
    idea_hooks = IdeaHookGenerator().generate(
        domain="perovskite solar cells",
        cutoff_year=cutoff_year,
        claims=merge_result.active_claims,
        mechanism_claims=mechanism_store.list_all(),
        run_id="synthetic_psc_2020",
    )
    gateway = RetrievalGateway(
        RetrievalCorpus(
            work_families=visible_families,
            source_spans={span.source_span_id: span for span in visible_spans},
            atomic_claims={claim.claim_id: claim for claim in merge_result.active_claims},
            mechanism_claims={
                mechanism.mechanism_claim_id: mechanism for mechanism in mechanism_store.list_all()
            },
            idea_hooks={hook.idea_hook_id: hook for hook in idea_hooks},
        )
    )
    idea_request = RetrievalRequest(
        run_id="synthetic_psc_2020",
        requester_agent_role="idea_generator",
        cutoff_year=cutoff_year,
        cutoff_date=cutoff_date,
        corpus_snapshot_id="synthetic_psc_2020",
        query_type="idea_hooks",
        query_text="passivation",
        max_results=100,
    )
    idea_cards = IdeaFactoryGraph(gateway).run(idea_request)

    future_idea_objects = FutureIdeaExtractor().extract(
        future_spans,
        public_date=min(record.public_date for record in future_records),
    )
    future_idea_clusters = FutureIdeaClusterer().cluster(
        future_idea_objects,
        domain="perovskite solar cells",
        future_window=future_window,
    )
    candidate_pairs = CandidatePairRetriever().retrieve(
        idea_cards,
        future_idea_objects,
        future_idea_clusters,
        max_pairs=500,
    )
    match_decisions = [M0M5Judge().judge(pair) for pair in candidate_pairs]
    novel_cluster_ids = NoveltyFilter().novel_cluster_ids(
        future_idea_clusters,
        pre_cutoff_known_ideas=[],
    )
    metrics = MetricsCalculator().compute(
        clusters=future_idea_clusters,
        match_decisions=match_decisions,
        novel_cluster_ids=novel_cluster_ids,
    )
    run_manifest = build_run_manifest(
        WorkflowContext(
            run_id="synthetic_psc_2020",
            domain="perovskite solar cells",
            cutoff_year=cutoff_year,
            cutoff_date=cutoff_date,
            corpus_snapshot_id="synthetic_psc_2020",
            future_snapshot_id="synthetic_psc_2021",
            future_window=future_window,
        ),
        {"idea_bank_id": "synthetic_psc_2020_idea_bank", "metrics": metrics},
    )
    artifacts = SyntheticRunArtifacts(
        run_manifest=run_manifest,
        source_spans=visible_spans,
        claims=merge_result.active_claims,
        mechanism_claims=mechanism_store.list_all(),
        idea_hooks=idea_hooks,
        idea_cards=idea_cards,
        future_idea_objects=future_idea_objects,
        future_idea_clusters=future_idea_clusters,
        match_decisions=match_decisions,
        metrics=metrics,
    )
    write_synthetic_artifacts(artifacts, output_dir)
    _ = future_families
    return artifacts


def write_synthetic_artifacts(artifacts: SyntheticRunArtifacts, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_json(output_dir / "run_manifest.json", artifacts.run_manifest.model_dump(mode="json"))
    _write_jsonl(output_dir / "source_spans.jsonl", artifacts.source_spans)
    _write_jsonl(output_dir / "claims.jsonl", artifacts.claims)
    _write_jsonl(output_dir / "mechanism_claims.jsonl", artifacts.mechanism_claims)
    _write_jsonl(output_dir / "idea_hooks.jsonl", artifacts.idea_hooks)
    _write_jsonl(output_dir / "idea_cards.jsonl", artifacts.idea_cards)
    _write_jsonl(output_dir / "future_idea_objects.jsonl", artifacts.future_idea_objects)
    _write_jsonl(output_dir / "future_idea_clusters.jsonl", artifacts.future_idea_clusters)
    _write_jsonl(output_dir / "match_decisions.jsonl", artifacts.match_decisions)
    _write_json(output_dir / "metrics.json", artifacts.metrics)


def _load_fixture_records(fixture_dir: Path) -> list[SyntheticPaperRecord]:
    path = fixture_dir / "papers.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"missing synthetic fixture: {path}")
    records: list[SyntheticPaperRecord] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        records.append(
            SyntheticPaperRecord(
                paper_id=str(raw["paper_id"]),
                work_family_id=str(raw["work_family_id"]),
                title=str(raw["title"]),
                public_date=date.fromisoformat(str(raw["public_date"])),
                split=str(raw["split"]),
                text=str(raw["text"]),
            )
        )
    return records


def _families(records: list[SyntheticPaperRecord]) -> dict[str, WorkFamily]:
    by_family: dict[str, list[SyntheticPaperRecord]] = {}
    for record in records:
        by_family.setdefault(record.work_family_id, []).append(record)
    return {
        work_family_id: WorkFamily(
            work_family_id=work_family_id,
            canonical_title=family_records[0].title,
            first_public_date=min(record.public_date for record in family_records),
            first_public_date_confidence=1.0,
            audit_status="ok",
        )
        for work_family_id, family_records in by_family.items()
    }


def _span_from_record(record: SyntheticPaperRecord, snapshot_id: str, *, cutoff_visible: bool) -> SourceSpan:
    return SourceSpan(
        source_span_id=f"span-{record.paper_id}",
        paper_id=record.paper_id,
        work_family_id=record.work_family_id,
        section_id=f"section-{record.paper_id}",
        snapshot_id=snapshot_id,
        canonical_section_type="abstract",
        text=record.text,
        char_start=0,
        char_end=len(record.text),
        span_hash=sha256(record.text.encode("utf-8")).hexdigest(),
        source_document_type="plain_text",
        source_path=f"tests/fixtures/synthetic_psc/{record.paper_id}.txt",
        source_artifact_hash=sha256(record.text.encode("utf-8")).hexdigest(),
        cutoff_visible=cutoff_visible,
    )


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, values: list[Any]) -> None:
    lines = [json.dumps(_to_json(value), sort_keys=True) for value in values]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _to_json(value: Any) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        dumped = value.model_dump(mode="json")
        if isinstance(dumped, dict):
            return dumped
    raise TypeError(f"unsupported artifact value: {type(value).__name__}")
