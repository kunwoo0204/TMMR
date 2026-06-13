from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime

from tmmr.policy import CutoffVisibilityService, VisibilityDecision
from tmmr.schemas import (
    AtomicClaim,
    IdeaHook,
    MechanismClaim,
    RetrievalRequest,
    RetrievalResult,
    SourceSpan,
    WorkFamily,
)

RETRIEVAL_POLICY_VERSION = "retrieval-policy-v1"


@dataclass(frozen=True)
class RetrievalLogEntry:
    run_id: str
    requester_agent_role: str
    query_type: str
    query_text: str
    returned_ids: tuple[str, ...]
    blocked_ids: tuple[str, ...]
    policy_version: str
    created_at: datetime


@dataclass
class RetrievalCorpus:
    work_families: dict[str, WorkFamily] = field(default_factory=dict)
    source_spans: dict[str, SourceSpan] = field(default_factory=dict)
    atomic_claims: dict[str, AtomicClaim] = field(default_factory=dict)
    mechanism_claims: dict[str, MechanismClaim] = field(default_factory=dict)
    idea_hooks: dict[str, IdeaHook] = field(default_factory=dict)


class RetrievalAccessError(ValueError):
    pass


class RetrievalGateway:
    def __init__(
        self,
        corpus: RetrievalCorpus,
        *,
        visibility_service: CutoffVisibilityService | None = None,
        max_context_results: int = 25,
    ) -> None:
        self._corpus = corpus
        self._visibility_service = visibility_service or CutoffVisibilityService()
        self._max_context_results = max_context_results
        self.retrieval_logs: list[RetrievalLogEntry] = []

    def query_source_spans(self, request: RetrievalRequest) -> list[RetrievalResult]:
        self._validate_request(request)
        results: list[RetrievalResult] = []
        blocked: list[str] = []
        for span in sorted(self._corpus.source_spans.values(), key=lambda item: item.source_span_id):
            if not self._text_matches(request.query_text, span.text):
                continue
            decision = self._span_access_decision(span, request)
            if decision is None:
                blocked.append(span.source_span_id)
                continue
            results.append(
                RetrievalResult(
                    result_id=span.source_span_id,
                    object_type="source_span",
                    cutoff_visible=decision.cutoff_visible,
                    work_family_id=span.work_family_id,
                    first_public_date=_required_first_public_date(decision),
                    source_span_ids=[span.source_span_id],
                    retrieval_policy_version=RETRIEVAL_POLICY_VERSION,
                    visibility_proof=self._visibility_proof(decision, request),
                    payload=span.model_dump(mode="json"),
                )
            )
            if len(results) >= request.max_results:
                break
        self._log(request, [result.result_id for result in results], blocked)
        return results

    def query_atomic_claims(self, request: RetrievalRequest) -> list[RetrievalResult]:
        self._validate_request(request)
        results: list[RetrievalResult] = []
        blocked: list[str] = []
        for claim in sorted(self._corpus.atomic_claims.values(), key=lambda item: item.claim_id):
            if not self._text_matches(request.query_text, claim.claim_text):
                continue
            span = self._corpus.source_spans.get(claim.source_span_id)
            if span is None:
                blocked.append(claim.claim_id)
                continue
            decision = self._span_access_decision(span, request)
            if decision is None:
                blocked.append(claim.claim_id)
                continue
            results.append(
                RetrievalResult(
                    result_id=claim.claim_id,
                    object_type="atomic_claim",
                    cutoff_visible=decision.cutoff_visible,
                    work_family_id=claim.work_family_id,
                    first_public_date=_required_first_public_date(decision),
                    source_span_ids=[claim.source_span_id],
                    claim_ids=[claim.claim_id],
                    retrieval_policy_version=RETRIEVAL_POLICY_VERSION,
                    visibility_proof=self._visibility_proof(decision, request),
                    payload=claim.model_dump(mode="json"),
                )
            )
            if len(results) >= request.max_results:
                break
        self._log(request, [result.result_id for result in results], blocked)
        return results

    def query_mechanism_claims(self, request: RetrievalRequest) -> list[RetrievalResult]:
        self._validate_request(request)
        results: list[RetrievalResult] = []
        blocked: list[str] = []
        for mechanism in sorted(
            self._corpus.mechanism_claims.values(), key=lambda item: item.mechanism_claim_id
        ):
            if not self._text_matches(request.query_text, mechanism.model_dump_json()):
                continue
            decision = self._access_decision_for_span_ids(mechanism.source_span_ids, request)
            if decision is None:
                blocked.append(mechanism.mechanism_claim_id)
                continue
            results.append(
                RetrievalResult(
                    result_id=mechanism.mechanism_claim_id,
                    object_type="mechanism_claim",
                    cutoff_visible=decision.cutoff_visible,
                    work_family_id=decision.work_family_id,
                    first_public_date=_required_first_public_date(decision),
                    source_span_ids=mechanism.source_span_ids,
                    claim_ids=mechanism.source_claim_ids,
                    mechanism_claim_ids=[mechanism.mechanism_claim_id],
                    retrieval_policy_version=RETRIEVAL_POLICY_VERSION,
                    visibility_proof=self._visibility_proof(decision, request),
                    payload=mechanism.model_dump(mode="json"),
                )
            )
            if len(results) >= request.max_results:
                break
        self._log(request, [result.result_id for result in results], blocked)
        return results

    def query_idea_hooks(self, request: RetrievalRequest) -> list[RetrievalResult]:
        self._validate_request(request)
        results: list[RetrievalResult] = []
        blocked: list[str] = []
        for hook in sorted(self._corpus.idea_hooks.values(), key=lambda item: item.idea_hook_id):
            haystack = f"{hook.problem_text} {hook.opportunity_text}"
            if not self._text_matches(request.query_text, haystack):
                continue
            decision = self._access_decision_for_span_ids(hook.source_span_ids, request)
            if decision is None:
                blocked.append(hook.idea_hook_id)
                continue
            results.append(
                RetrievalResult(
                    result_id=hook.idea_hook_id,
                    object_type="idea_hook",
                    cutoff_visible=decision.cutoff_visible,
                    work_family_id=decision.work_family_id,
                    first_public_date=_required_first_public_date(decision),
                    source_span_ids=hook.source_span_ids,
                    claim_ids=hook.source_claim_ids,
                    mechanism_claim_ids=hook.mechanism_claim_ids,
                    retrieval_policy_version=RETRIEVAL_POLICY_VERSION,
                    visibility_proof=self._visibility_proof(decision, request),
                    payload=hook.model_dump(mode="json"),
                )
            )
            if len(results) >= request.max_results:
                break
        self._log(request, [result.result_id for result in results], blocked)
        return results

    def get_context_capsule(self, request: RetrievalRequest) -> RetrievalResult:
        self._validate_request(request)
        span_results = self.query_source_spans(
            request.model_copy(
                update={"query_type": "source_spans", "max_results": self._max_context_results}
            )
        )
        if not span_results:
            raise RetrievalAccessError("context capsule requires at least one visible source span")

        span_ids = [span_id for result in span_results for span_id in result.source_span_ids]
        span_id_set = set(span_ids)
        claims = [
            claim for claim in self._corpus.atomic_claims.values() if claim.source_span_id in span_id_set
        ]
        mechanisms = [
            mechanism
            for mechanism in self._corpus.mechanism_claims.values()
            if set(mechanism.source_span_ids).issubset(span_id_set)
        ]
        first = span_results[0]
        return RetrievalResult(
            result_id=f"context:{request.run_id}:{len(self.retrieval_logs)}",
            object_type="context",
            cutoff_visible=first.cutoff_visible,
            work_family_id=first.work_family_id,
            first_public_date=first.first_public_date,
            source_span_ids=span_ids,
            claim_ids=[claim.claim_id for claim in claims],
            mechanism_claim_ids=[mechanism.mechanism_claim_id for mechanism in mechanisms],
            retrieval_policy_version=RETRIEVAL_POLICY_VERSION,
            visibility_proof={
                "capsule_result_count": len(span_results),
                "retrieval_policy_version": RETRIEVAL_POLICY_VERSION,
                "evaluation_mode": request.evaluation_mode,
                "future_target": not first.cutoff_visible,
            },
            payload={
                "source_spans": [result.payload for result in span_results],
                "atomic_claims": [claim.model_dump(mode="json") for claim in claims],
                "mechanism_claims": [mechanism.model_dump(mode="json") for mechanism in mechanisms],
            },
        )

    def _access_decision_for_span_ids(
        self, source_span_ids: list[str], request: RetrievalRequest
    ) -> VisibilityDecision | None:
        decisions: list[VisibilityDecision] = []
        for source_span_id in source_span_ids:
            span = self._corpus.source_spans.get(source_span_id)
            if span is None:
                return None
            decision = self._span_access_decision(span, request)
            if decision is None:
                return None
            decisions.append(decision)
        if not decisions:
            return None
        return decisions[0]

    def _span_access_decision(
        self,
        span: SourceSpan,
        request: RetrievalRequest,
    ) -> VisibilityDecision | None:
        if span.source_document_type == "pdf_text_layer":
            return None
        if span.source_document_type == "grobid_tei_from_pdf" and not (
            span.extraction_artifact_id and span.intermediate_artifact_path
        ):
            return None
        family = self._corpus.work_families.get(span.work_family_id)
        if family is None or family.first_public_date is None:
            return None

        cutoff_decision = self._visibility_service.is_visible(family, request.cutoff_date)
        if cutoff_decision.cutoff_visible and span.cutoff_visible:
            return cutoff_decision

        if request.requester_agent_role == "evaluator" and request.evaluation_mode:
            if family.audit_status == "ok" and family.first_public_date > request.cutoff_date:
                return VisibilityDecision(
                    work_family_id=family.work_family_id,
                    cutoff_visible=False,
                    first_public_date=family.first_public_date,
                    reason="future target access allowed for evaluator evaluation_mode",
                )
        return None

    def _validate_request(self, request: RetrievalRequest) -> None:
        if request.max_results > self._max_context_results and request.query_type == "context_capsule":
            raise RetrievalAccessError("requested context exceeds run policy")
        if request.requester_agent_role != "evaluator" and request.evaluation_mode:
            raise RetrievalAccessError("only evaluator role may request evaluation mode")

    @staticmethod
    def _visibility_proof(
        decision: VisibilityDecision,
        request: RetrievalRequest,
    ) -> dict[str, str | bool | None]:
        proof = decision.proof()
        proof["evaluation_mode"] = request.evaluation_mode
        proof["future_target"] = (
            request.requester_agent_role == "evaluator"
            and request.evaluation_mode
            and not decision.cutoff_visible
        )
        proof["retrieval_policy_version"] = RETRIEVAL_POLICY_VERSION
        return proof

    def _log(self, request: RetrievalRequest, returned_ids: list[str], blocked_ids: list[str]) -> None:
        self.retrieval_logs.append(
            RetrievalLogEntry(
                run_id=request.run_id,
                requester_agent_role=request.requester_agent_role,
                query_type=request.query_type,
                query_text=request.query_text,
                returned_ids=tuple(returned_ids),
                blocked_ids=tuple(blocked_ids),
                policy_version=RETRIEVAL_POLICY_VERSION,
                created_at=datetime.now(UTC),
            )
        )

    @staticmethod
    def _text_matches(query_text: str, text: str) -> bool:
        query = query_text.strip().lower()
        if not query:
            return True
        return query in text.lower()


def _required_first_public_date(decision: VisibilityDecision) -> date:
    if decision.first_public_date is None:
        raise RetrievalAccessError("visibility proof requires first_public_date")
    return decision.first_public_date
