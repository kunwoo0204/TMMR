from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import re

from tmmr.schemas import FutureIdeaCluster, FutureIdeaObject, IdeaCard, MatchDecision, MatchLevel, SourceSpan


@dataclass(frozen=True)
class CandidatePair:
    idea_card: IdeaCard
    future_idea: FutureIdeaObject
    cluster_id: str


class FutureIdeaExtractor:
    def extract(
        self,
        spans: list[SourceSpan],
        *,
        public_date: date | None = None,
        public_dates_by_family: dict[str, date] | None = None,
    ) -> list[FutureIdeaObject]:
        ideas: list[FutureIdeaObject] = []
        for span in spans:
            span_public_date = public_date
            if public_dates_by_family is not None:
                span_public_date = public_dates_by_family.get(span.work_family_id)
            if span_public_date is None:
                raise ValueError(f"missing future public date for {span.work_family_id}")
            text = span.text
            ideas.append(
                FutureIdeaObject(
                    future_idea_id=_stable_id("future", span.source_span_id, text),
                    work_family_id=span.work_family_id,
                    public_date=span_public_date,
                    source_span_ids=[span.source_span_id],
                    problem={"outcome": _problem_label(text), "text": text},
                    stress=_stress_label(text),
                    material_system="perovskite solar cell",
                    intervention={
                        "intervention_family": _intervention_family(text),
                        "text": text,
                    },
                    process=_process_label(text),
                    mechanism_claims=[_mechanism_label(text)],
                    evidence_records=[],
                    claimed_novelty="future paper claim",
                    extraction_confidence=0.8,
                )
            )
        return ideas


class FutureIdeaClusterer:
    def cluster(self, future_ideas: list[FutureIdeaObject], *, domain: str, future_window: str) -> list[FutureIdeaCluster]:
        grouped: dict[str, list[FutureIdeaObject]] = defaultdict(list)
        for future_idea in future_ideas:
            key = str(future_idea.intervention.get("intervention_family", "unknown"))
            grouped[key].append(future_idea)

        clusters: list[FutureIdeaCluster] = []
        for key, members in sorted(grouped.items()):
            clusters.append(
                FutureIdeaCluster(
                    cluster_id=_stable_id("cluster", key, future_window),
                    domain=domain,
                    future_window=future_window,
                    centroid={
                        "intervention_family": key,
                        "problem": members[0].problem,
                        "mechanism": members[0].mechanism_claims[0] if members[0].mechanism_claims else "",
                        "signature": _future_novelty_key(members[0]),
                    },
                    member_future_idea_ids=[member.future_idea_id for member in members],
                )
            )
        return clusters


class CandidatePairRetriever:
    def retrieve(
        self,
        idea_cards: list[IdeaCard],
        future_ideas: list[FutureIdeaObject],
        clusters: list[FutureIdeaCluster],
        *,
        max_pairs: int = 100,
    ) -> list[CandidatePair]:
        cluster_by_future_id = {
            future_idea_id: cluster.cluster_id
            for cluster in clusters
            for future_idea_id in cluster.member_future_idea_ids
        }
        pairs: list[CandidatePair] = []
        for idea in idea_cards:
            for future in future_ideas:
                if _overlap(_idea_text(idea), _future_text(future)) or len(pairs) < max_pairs:
                    pairs.append(
                        CandidatePair(
                            idea_card=idea,
                            future_idea=future,
                            cluster_id=cluster_by_future_id[future.future_idea_id],
                        )
                    )
                if len(pairs) >= max_pairs:
                    return pairs
        return pairs


class M0M5Judge:
    def judge(self, pair: CandidatePair) -> MatchDecision:
        idea = pair.idea_card
        future = pair.future_idea
        problem_match = _overlap(_dict_text(idea.problem), _dict_text(future.problem))
        stress_match = _overlap(idea.stress, future.stress)
        material_system_match = _overlap(idea.material_system, future.material_system)
        intervention_family_match = _overlap(
            _dict_text(idea.intervention),
            _dict_text(future.intervention),
        )
        process_match = bool(future.process) and _overlap(
            str(idea.intervention.get("process_stage", "")),
            future.process or "",
        )
        location_match = _overlap(idea.location, _future_text(future))
        mechanism_match = _overlap(
            _dict_text(idea.mechanism_hypothesis),
            " ".join(future.mechanism_claims),
        )
        causal_subgraph_match = mechanism_match and intervention_family_match
        design_rule_match = causal_subgraph_match and location_match
        evidence_plan_match = _overlap(" ".join(idea.evidence_plan), _future_text(future))
        final_level = _match_level(
            problem_match=problem_match,
            intervention_family_match=intervention_family_match,
            mechanism_match=mechanism_match,
            causal_subgraph_match=causal_subgraph_match,
            design_rule_match=design_rule_match,
            material_system_match=material_system_match,
            process_match=process_match,
            location_match=location_match,
        )
        return MatchDecision(
            match_id=_stable_id("match", idea.idea_id, future.future_idea_id, final_level),
            idea_id=idea.idea_id,
            future_idea_id=future.future_idea_id,
            cluster_id=pair.cluster_id,
            problem_match=problem_match,
            stress_match=stress_match,
            material_system_match=material_system_match,
            intervention_family_match=intervention_family_match,
            process_match=process_match,
            location_match=location_match,
            mechanism_match=mechanism_match,
            causal_subgraph_match=causal_subgraph_match,
            design_rule_match=design_rule_match,
            evidence_plan_match=evidence_plan_match,
            final_match_level=final_level,
            rationale=f"Deterministic fake judge assigned {final_level}.",
        )


class NoveltyFilter:
    def novel_cluster_ids(
        self,
        clusters: list[FutureIdeaCluster],
        pre_cutoff_known_ideas: list[FutureIdeaObject] | None = None,
        known_pre_cutoff_signatures: set[str] | None = None,
    ) -> set[str]:
        known_keys = known_pre_cutoff_signatures or set()
        if pre_cutoff_known_ideas is not None:
            known_keys = known_keys | {_future_novelty_key(idea) for idea in pre_cutoff_known_ideas}
        novel: set[str] = set()
        for cluster in clusters:
            cluster_key = _cluster_novelty_key(cluster)
            if cluster_key not in known_keys:
                novel.add(cluster.cluster_id)
        return novel


class MetricsCalculator:
    def compute(
        self,
        *,
        clusters: list[FutureIdeaCluster],
        match_decisions: list[MatchDecision],
        novel_cluster_ids: set[str],
    ) -> dict[str, float]:
        total = max(len(clusters), 1)
        m3_clusters = _covered_clusters(match_decisions, minimum_level="M3")
        m4_clusters = _covered_clusters(match_decisions, minimum_level="M4")
        novel_total = max(len(novel_cluster_ids), 1)
        return {
            "cluster_coverage_M3": len(m3_clusters) / total,
            "cluster_coverage_M4": len(m4_clusters) / total,
            "novel_cluster_coverage_M3": len(m3_clusters & novel_cluster_ids) / novel_total,
            "novel_cluster_coverage_M4": len(m4_clusters & novel_cluster_ids) / novel_total,
        }


def _match_level(
    *,
    problem_match: bool,
    intervention_family_match: bool,
    mechanism_match: bool,
    causal_subgraph_match: bool,
    design_rule_match: bool,
    material_system_match: bool,
    process_match: bool,
    location_match: bool,
) -> MatchLevel:
    if design_rule_match and material_system_match and process_match and location_match:
        return "M5"
    if causal_subgraph_match or design_rule_match:
        return "M4"
    if problem_match and intervention_family_match and mechanism_match:
        return "M3"
    if problem_match and intervention_family_match:
        return "M2"
    if problem_match:
        return "M1"
    return "M0"


def _covered_clusters(match_decisions: list[MatchDecision], *, minimum_level: str) -> set[str]:
    minimum = int(minimum_level[1])
    return {
        decision.cluster_id
        for decision in match_decisions
        if int(decision.final_match_level[1]) >= minimum
    }


def _problem_label(text: str) -> str:
    lower = text.lower()
    if "recombination" in lower:
        return "interfacial recombination"
    if "stability" in lower or "degradation" in lower:
        return "operational stability"
    return "perovskite performance"


def _stress_label(text: str) -> str:
    lower = text.lower()
    if "heat" in lower:
        return "heat stress"
    if "moisture" in lower:
        return "moisture stress"
    return "operational stability"


def _intervention_family(text: str) -> str:
    lower = text.lower()
    if "passivation" in lower or "passivant" in lower:
        return "buried-interface passivation transfer"
    if "additive" in lower:
        return "additive engineering"
    return "interface engineering"


def _process_label(text: str) -> str:
    lower = text.lower()
    if "buried" in lower:
        return "interface treatment before absorber deposition"
    return "device processing"


def _mechanism_label(text: str) -> str:
    lower = text.lower()
    if "recombination" in lower:
        return "trap-mediated recombination"
    if "ion" in lower:
        return "ion migration"
    return "mechanism pathway"


def _idea_text(idea: IdeaCard) -> str:
    return " ".join(
        [
            _dict_text(idea.problem),
            idea.stress,
            idea.location,
            idea.material_system,
            _dict_text(idea.mechanism_hypothesis),
            _dict_text(idea.intervention),
            " ".join(idea.evidence_plan),
        ]
    )


def _future_text(future: FutureIdeaObject) -> str:
    return " ".join(
        [
            _dict_text(future.problem),
            future.stress,
            future.material_system,
            _dict_text(future.intervention),
            future.process or "",
            " ".join(future.mechanism_claims),
        ]
    )


def _dict_text(value: dict[str, object]) -> str:
    return " ".join(str(item) for item in value.values())


def _overlap(left: str, right: str) -> bool:
    left_terms = _terms(left)
    right_terms = _terms(right)
    return bool(left_terms & right_terms)


def _terms(text: str) -> set[str]:
    stop = {"the", "and", "or", "to", "a", "of", "in", "under", "with", "can"}
    return {term for term in re.findall(r"[a-z0-9+-]+", text.lower()) if term not in stop}


def _future_novelty_key(future: FutureIdeaObject) -> str:
    return f"{future.problem.get('outcome')}::{future.intervention.get('intervention_family')}"


def _cluster_novelty_key(cluster: FutureIdeaCluster) -> str:
    signature = cluster.centroid.get("signature")
    if signature is not None:
        return str(signature)
    problem = cluster.centroid.get("problem")
    outcome = problem.get("outcome") if isinstance(problem, dict) else None
    return f"{outcome}::{cluster.centroid.get('intervention_family')}"


def _stable_id(prefix: str, *parts: str) -> str:
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"
