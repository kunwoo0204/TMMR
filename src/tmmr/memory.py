from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
from typing import Literal

from tmmr.schemas import AtomicClaim, IdeaHook, MechanismClaim, WikiPage, WikiParagraph


@dataclass(frozen=True)
class ClaimMergeResult:
    active_claims: list[AtomicClaim]
    merged_claims: list[AtomicClaim]
    conflicting_claims: list[AtomicClaim]


class ClaimMergeService:
    def merge(self, claims: list[AtomicClaim]) -> ClaimMergeResult:
        active_by_key: dict[tuple[str, str, str], AtomicClaim] = {}
        active: list[AtomicClaim] = []
        merged: list[AtomicClaim] = []
        conflicts: list[AtomicClaim] = []

        for claim in claims:
            duplicate_key = _duplicate_key(claim)
            conflict = _find_conflict(claim, active)
            if duplicate_key in active_by_key:
                merged.append(claim.model_copy(update={"status": "merged"}))
                continue
            if conflict is not None:
                conflicts.append(claim.model_copy(update={"status": "conflicting"}))
                if conflict.status != "conflicting":
                    conflicts.append(conflict.model_copy(update={"status": "conflicting"}))
                active.append(claim)
                active_by_key[duplicate_key] = claim
                continue
            active_by_key[duplicate_key] = claim
            active.append(claim)

        return ClaimMergeResult(
            active_claims=active,
            merged_claims=merged,
            conflicting_claims=conflicts,
        )


@dataclass
class MechanismClaimStore:
    _claims: dict[str, MechanismClaim] = field(default_factory=dict)

    def upsert(self, mechanism_claim: MechanismClaim) -> None:
        self._claims[mechanism_claim.mechanism_claim_id] = mechanism_claim

    def list_all(self) -> list[MechanismClaim]:
        return [self._claims[key] for key in sorted(self._claims)]

    def list_by_claim_id(self, claim_id: str) -> list[MechanismClaim]:
        return [
            mechanism
            for mechanism in self.list_all()
            if claim_id in mechanism.source_claim_ids
        ]


class IdeaHookGenerator:
    def generate(
        self,
        *,
        domain: str,
        cutoff_year: int,
        claims: list[AtomicClaim],
        mechanism_claims: list[MechanismClaim],
        run_id: str,
    ) -> list[IdeaHook]:
        hooks: list[IdeaHook] = []
        claims_by_id = {claim.claim_id: claim for claim in claims}
        for mechanism in mechanism_claims:
            linked_claims = [
                claims_by_id[claim_id]
                for claim_id in mechanism.source_claim_ids
                if claim_id in claims_by_id
            ]
            source_span_ids = _unique(
                [
                    span_id
                    for claim in linked_claims
                    for span_id in [claim.source_span_id]
                ]
                + mechanism.source_span_ids
            )
            if not linked_claims or not source_span_ids:
                continue
            problem_text = (
                f"{mechanism.target_node.label} remains a limiting pathway in {domain}."
            )
            opportunity_text = (
                f"Test whether {mechanism.source_node.label} can {mechanism.relation_type} "
                f"{mechanism.target_node.label} at {mechanism.spatial_location or 'the target location'}."
            )
            hooks.append(
                IdeaHook(
                    idea_hook_id=_stable_id("hook", mechanism.mechanism_claim_id, run_id),
                    domain=domain,
                    problem_text=problem_text,
                    opportunity_text=opportunity_text,
                    source_claim_ids=[claim.claim_id for claim in linked_claims],
                    mechanism_claim_ids=[mechanism.mechanism_claim_id],
                    source_span_ids=source_span_ids,
                    cutoff_year=cutoff_year,
                    score=max(mechanism.causal_confidence, 0.5),
                )
            )
        return hooks


class MarkdownWikiViewGenerator:
    def generate(
        self,
        *,
        title: str,
        page_type: Literal[
            "problem",
            "intervention",
            "mechanism",
            "evidence_method",
            "idea_hook",
        ],
        claims: list[AtomicClaim],
        mechanism_claims: list[MechanismClaim],
        run_id: str,
    ) -> WikiPage:
        page_id = _stable_id("wiki", page_type, title)
        paragraphs: list[WikiParagraph] = []
        for claim in claims:
            paragraphs.append(
                WikiParagraph(
                    paragraph_id=_stable_id("paragraph", page_id, claim.claim_id),
                    wiki_page_id=page_id,
                    markdown_text=(
                        f"- {claim.claim_text} "
                        f"(claim_id: {claim.claim_id}; source_span_id: {claim.source_span_id})"
                    ),
                    claim_ids=[claim.claim_id],
                    source_span_ids=[claim.source_span_id],
                    mechanism_claim_ids=[],
                    created_by_run_id=run_id,
                )
            )
        for mechanism in mechanism_claims:
            paragraphs.append(
                WikiParagraph(
                    paragraph_id=_stable_id(
                        "paragraph",
                        page_id,
                        mechanism.mechanism_claim_id,
                    ),
                    wiki_page_id=page_id,
                    markdown_text=(
                        f"- {mechanism.source_node.label} {mechanism.relation_type} "
                        f"{mechanism.target_node.label} "
                        f"(mechanism_claim_id: {mechanism.mechanism_claim_id}; "
                        f"source_span_id: {', '.join(mechanism.source_span_ids)})"
                    ),
                    claim_ids=mechanism.source_claim_ids,
                    source_span_ids=mechanism.source_span_ids,
                    mechanism_claim_ids=[mechanism.mechanism_claim_id],
                    created_by_run_id=run_id,
                )
            )
        return WikiPage(
            wiki_page_id=page_id,
            page_type=page_type,
            title=title,
            paragraphs=paragraphs,
        )


def _duplicate_key(claim: AtomicClaim) -> tuple[str, str, str]:
    return (
        _normalize(claim.subject_text),
        _normalize(claim.relation_text),
        _normalize(claim.object_text),
    )


def _find_conflict(claim: AtomicClaim, active_claims: list[AtomicClaim]) -> AtomicClaim | None:
    for active in active_claims:
        if (
            _normalize(claim.subject_text) == _normalize(active.subject_text)
            and _normalize(claim.relation_text) == _normalize(active.relation_text)
            and _normalize(claim.object_text) != _normalize(active.object_text)
        ):
            return active
    return None


def _normalize(value: str) -> str:
    return " ".join(value.lower().split())


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        if value not in seen:
            output.append(value)
            seen.add(value)
    return output


def _stable_id(prefix: str, *parts: str) -> str:
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"
