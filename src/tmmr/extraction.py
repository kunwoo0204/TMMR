from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import re
from typing import Protocol

from tmmr.schemas import (
    AtomicClaim,
    ClaimType,
    EvidenceLevel,
    EvidenceRecord,
    MechanismClaim,
    MechanismNodeRef,
    RelationType,
    SourceSpan,
)

EXTRACTOR_VERSION = "fake-extractor-v1"
DIRECT_EVIDENCE_HINTS = {
    "measured",
    "measurement",
    "xrd",
    "sem",
    "trpl",
    "plqy",
    "ftir",
    "xps",
    "spectrum",
    "spectra",
    "device efficiency",
    "pce",
    "voc",
}


class StructuredExtractionBackend(Protocol):
    def extract_claims(self, spans: list[SourceSpan]) -> list[AtomicClaim]:
        pass

    def extract_evidence(self, spans: list[SourceSpan]) -> list[EvidenceRecord]:
        pass

    def draft_mechanisms(
        self,
        claims: list[AtomicClaim],
        evidence_records: list[EvidenceRecord],
    ) -> list[MechanismClaim]:
        pass


@dataclass(frozen=True)
class FakeStructuredExtractionBackend:
    extractor_version: str = EXTRACTOR_VERSION

    def extract_claims(self, spans: list[SourceSpan]) -> list[AtomicClaim]:
        return [_claim_from_span(span) for span in spans]

    def extract_evidence(self, spans: list[SourceSpan]) -> list[EvidenceRecord]:
        return [_evidence_from_span(span) for span in spans]

    def draft_mechanisms(
        self,
        claims: list[AtomicClaim],
        evidence_records: list[EvidenceRecord],
    ) -> list[MechanismClaim]:
        evidence_ids = [record.evidence_id for record in evidence_records]
        mechanisms: list[MechanismClaim] = []
        for claim in claims:
            if claim.claim_type not in {"mechanism_claim", "intervention_claim"}:
                continue
            mechanisms.append(
                MechanismClaim(
                    mechanism_claim_id=_stable_id("mechanism", claim.claim_id),
                    source_node=MechanismNodeRef(
                        node_id=_stable_id("intervention", claim.subject_text),
                        node_type="Intervention",
                        label=claim.subject_text,
                    ),
                    target_node=MechanismNodeRef(
                        node_id=_stable_id("mechanism", claim.object_text),
                        node_type="Mechanism",
                        label=claim.object_text,
                    ),
                    relation_type=_relation_type(claim.relation_text),
                    effect_sign="positive",
                    spatial_location=_location_hint(claim.claim_text),
                    time_stage=None,
                    scale="device",
                    supporting_evidence_ids=evidence_ids,
                    source_claim_ids=[claim.claim_id],
                    source_span_ids=[claim.source_span_id],
                    extraction_confidence=claim.extraction_confidence,
                    evidence_confidence=0.6 if evidence_ids else 0.2,
                    causal_confidence=0.5,
                )
            )
        return mechanisms


class InstructorStructuredExtractionBackend:
    def __init__(self, instructor_client: object | None = None) -> None:
        self._client = instructor_client

    def extract_claims(self, spans: list[SourceSpan]) -> list[AtomicClaim]:
        self._require_client()
        raise NotImplementedError("Instructor-backed claim extraction is not enabled in local tests")

    def extract_evidence(self, spans: list[SourceSpan]) -> list[EvidenceRecord]:
        self._require_client()
        raise NotImplementedError("Instructor-backed evidence extraction is not enabled in local tests")

    def draft_mechanisms(
        self,
        claims: list[AtomicClaim],
        evidence_records: list[EvidenceRecord],
    ) -> list[MechanismClaim]:
        self._require_client()
        raise NotImplementedError("Instructor-backed mechanism extraction is not enabled in local tests")

    def _require_client(self) -> None:
        if self._client is None:
            raise RuntimeError("Instructor extraction requires an explicit client; fake mode is default")


class ClaimExtractionAgent:
    def __init__(self, backend: StructuredExtractionBackend | None = None) -> None:
        self._backend = backend or FakeStructuredExtractionBackend()

    def extract(self, spans: list[SourceSpan]) -> list[AtomicClaim]:
        return self._backend.extract_claims(spans)


class EvidenceExtractionAgent:
    def __init__(self, backend: StructuredExtractionBackend | None = None) -> None:
        self._backend = backend or FakeStructuredExtractionBackend()

    def extract(self, spans: list[SourceSpan]) -> list[EvidenceRecord]:
        return self._backend.extract_evidence(spans)


class MechanismClaimDraftAgent:
    def __init__(self, backend: StructuredExtractionBackend | None = None) -> None:
        self._backend = backend or FakeStructuredExtractionBackend()

    def extract(
        self,
        claims: list[AtomicClaim],
        evidence_records: list[EvidenceRecord],
    ) -> list[MechanismClaim]:
        return self._backend.draft_mechanisms(claims, evidence_records)


def _claim_from_span(span: SourceSpan) -> AtomicClaim:
    subject, relation, obj = _subject_relation_object(span.text)
    return AtomicClaim(
        claim_id=_stable_id("claim", span.source_span_id, span.text),
        source_span_id=span.source_span_id,
        paper_id=span.paper_id,
        work_family_id=span.work_family_id,
        claim_type=_claim_type(span.text),
        claim_text=span.text,
        subject_text=subject,
        relation_text=relation,
        object_text=obj,
        extraction_confidence=0.8,
        cutoff_visible=span.cutoff_visible,
    )


def _evidence_from_span(span: SourceSpan) -> EvidenceRecord:
    direct = _has_direct_evidence(span.text)
    evidence_type: EvidenceLevel = "direct_measurement" if direct else "author_claim_only"
    return EvidenceRecord(
        evidence_id=_stable_id("evidence", span.source_span_id, span.text),
        source_span_id=span.source_span_id,
        evidence_type=evidence_type,
        method=_method_hint(span.text) if direct else None,
        observed_signal=span.text,
        measured_quantity=_measured_quantity(span.text) if direct else {},
        sample_context="perovskite solar cell",
        evidence_confidence=0.75 if direct else 0.35,
    )


def _claim_type(text: str) -> ClaimType:
    lowered = text.lower()
    if "future" in lowered or "should" in lowered:
        return "future_work_claim"
    if any(word in lowered for word in ("suppress", "reduce", "increase", "enhance", "stabilize")):
        return "mechanism_claim"
    if any(word in lowered for word in ("additive", "passivation", "coating", "treatment")):
        return "intervention_claim"
    return "property_claim"


def _subject_relation_object(text: str) -> tuple[str, str, str]:
    lowered = text.lower()
    patterns = [
        ("suppresses", r"(.+?)\s+suppress(?:es)?\s+(.+)"),
        ("reduces", r"(.+?)\s+reduc(?:es|ed)?\s+(.+)"),
        ("increases", r"(.+?)\s+increas(?:es|ed)?\s+(.+)"),
        ("enhances", r"(.+?)\s+enhanc(?:es|ed)?\s+(.+)"),
        ("stabilizes", r"(.+?)\s+stabili(?:zes|zed)?\s+(.+)"),
    ]
    for relation, pattern in patterns:
        match = re.search(pattern, lowered)
        if match:
            return _clean_phrase(match.group(1)), relation, _clean_phrase(match.group(2))
    words = _clean_phrase(text).split()
    subject = " ".join(words[:3]) if words else "unknown subject"
    obj = " ".join(words[-4:]) if words else "unknown object"
    return subject, "relates_to", obj


def _relation_type(relation: str) -> RelationType:
    if "suppress" in relation:
        return "suppresses"
    if "reduce" in relation:
        return "decreases"
    if "increase" in relation:
        return "increases"
    if "enhance" in relation:
        return "enhances"
    if "stabilize" in relation:
        return "stabilizes"
    return "correlates_with"


def _has_direct_evidence(text: str) -> bool:
    lowered = text.lower()
    has_method = any(hint in lowered for hint in DIRECT_EVIDENCE_HINTS)
    has_numeric_result = bool(
        re.search(r"\b\d+(?:\.\d+)?(?:\s*(?:hours?|ns|nm|ev|ma|v|%))?\b", lowered)
    )
    return has_method and has_numeric_result


def _method_hint(text: str) -> str:
    lowered = text.lower()
    for hint in sorted(DIRECT_EVIDENCE_HINTS):
        if hint in lowered:
            return hint.upper()
    return "reported measurement"


def _measured_quantity(text: str) -> dict[str, str]:
    lowered = text.lower()
    match = re.search(r"\b\d+(?:\.\d+)?\s*(?:hours?|ns|nm|ev|ma|v|%)\b", lowered)
    if match is None:
        match = re.search(r"\b\d+(?:\.\d+)?\b", lowered)
    if match is None:
        return {}
    return {"reported_value": match.group(0)}


def _location_hint(text: str) -> str | None:
    lowered = text.lower()
    if "buried" in lowered:
        return "buried interface"
    if "interface" in lowered:
        return "interface"
    return None


def _clean_phrase(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9 %.\-]+", " ", text).strip(" .").strip() or "unknown"


def _stable_id(prefix: str, *parts: str) -> str:
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"
