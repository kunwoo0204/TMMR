from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, model_validator

SchemaVersion = Literal["v1"]

SourceDocumentType = Literal[
    "openalex_abstract",
    "crossref_metadata",
    "arxiv_metadata",
    "arxiv_text",
    "s2orc_json",
    "jats_xml",
    "tei_xml",
    "plain_text",
    "markdown",
    "pdf_text_layer",
    "grobid_tei_from_pdf",
]

CanonicalSectionType = Literal[
    "abstract",
    "introduction",
    "background",
    "conclusion",
    "summary",
    "outlook",
    "future_work",
    "other",
]

ClaimType = Literal[
    "problem_claim",
    "intervention_claim",
    "processing_claim",
    "structure_claim",
    "property_claim",
    "mechanism_claim",
    "performance_claim",
    "reliability_claim",
    "limitation_claim",
    "future_work_claim",
    "contradiction_claim",
]

EvidenceLevel = Literal[
    "author_claim_only",
    "contains_method_reference",
    "contains_numeric_result",
    "indirect_supporting",
    "direct_measurement",
    "contradictory",
    "ambiguous",
    "requires_full_text_validation",
]

RelationType = Literal[
    "causes",
    "increases",
    "decreases",
    "suppresses",
    "enhances",
    "stabilizes",
    "destabilizes",
    "enables",
    "inhibits",
    "correlates_with",
    "has_no_observed_effect",
    "mixed_effect",
    "nonmonotonic_effect",
]

MatchLevel = Literal["M0", "M1", "M2", "M3", "M4", "M5"]

RequesterAgentRole = Literal[
    "corpus_builder",
    "extractor",
    "memory_builder",
    "idea_generator",
    "evaluator",
    "workflow",
]


class TmmrModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        str_strip_whitespace=True,
        validate_assignment=True,
    )


class WorkFamily(TmmrModel):
    work_family_id: str = Field(min_length=1)
    canonical_title: str = Field(min_length=1)
    first_public_date: date | None = None
    first_public_date_confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    audit_status: Literal["ok", "audit_required", "blocked"] = "ok"


class WorkFamilyMember(TmmrModel):
    work_family_id: str = Field(min_length=1)
    paper_id: str = Field(min_length=1)
    version_type: str = Field(min_length=1)
    merge_confidence: float = Field(ge=0.0, le=1.0)
    merge_reason: str = Field(min_length=1)


class PaperRecord(TmmrModel):
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    abstract: str | None = None
    doi: str | None = None
    venue: str | None = None
    publication_year: int | None = Field(default=None, ge=1800)
    openalex_id: str | None = None
    arxiv_id: str | None = None
    public_date: date | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SourcePublicDate(TmmrModel):
    date_id: str = Field(min_length=1)
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    source: Literal["openalex", "crossref", "arxiv", "publisher", "local"]
    date_type: str = Field(min_length=1)
    date_value: date
    confidence: float = Field(ge=0.0, le=1.0)
    raw_record_hash: str = Field(min_length=1)
    harvested_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    usable_for_cutoff: bool


class CorpusSnapshot(TmmrModel):
    snapshot_id: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    cutoff_year: int = Field(ge=1800)
    cutoff_date: date
    build_version: str = Field(min_length=1)
    frozen: bool = False
    manifest_hash: str | None = None
    visible_work_family_ids: list[str] = Field(default_factory=list)
    future_work_family_ids: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def cutoff_date_must_match_year(self) -> CorpusSnapshot:
        if self.cutoff_date.year != self.cutoff_year:
            raise ValueError("cutoff_date.year must match cutoff_year")
        return self


class RawSourceDocument(TmmrModel):
    raw_document_id: str = Field(min_length=1)
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    document_type: SourceDocumentType
    storage_path: str = Field(min_length=1)
    content_hash: str = Field(min_length=1)
    source: str = "local"
    acquired_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    extraction_status: str = "pending"


class TextExtractionArtifact(TmmrModel):
    extraction_artifact_id: str = Field(min_length=1)
    raw_document_id: str = Field(min_length=1)
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    extractor_name: Literal["none", "text_xml_normalizer", "grobid"]
    extractor_version: str | None = None
    output_document_type: SourceDocumentType
    output_storage_path: str = Field(min_length=1)
    output_hash: str = Field(min_length=1)
    text_coverage_score: float | None = Field(default=None, ge=0.0, le=1.0)
    section_quality_score: float | None = Field(default=None, ge=0.0, le=1.0)
    status: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class PaperSection(TmmrModel):
    section_id: str = Field(min_length=1)
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    raw_document_id: str = Field(min_length=1)
    extraction_artifact_id: str | None = None
    canonical_section_type: CanonicalSectionType
    original_heading: str | None = None
    heading_path: list[str] = Field(default_factory=list)
    text: str = Field(min_length=1)
    char_start: int = Field(ge=0)
    char_end: int = Field(gt=0)
    section_order: int = Field(ge=0)
    source_document_type: SourceDocumentType
    parser_name: str = Field(min_length=1)
    parser_version: str = Field(min_length=1)
    normalizer_version: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
    content_hash: str = Field(min_length=1)

    @model_validator(mode="after")
    def section_range_must_be_ordered(self) -> PaperSection:
        if self.char_end <= self.char_start:
            raise ValueError("char_end must be greater than char_start")
        return self


class SourceSpan(TmmrModel):
    source_span_id: str = Field(
        min_length=1,
        validation_alias=AliasChoices("source_span_id", "span_id"),
        serialization_alias="source_span_id",
    )
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    section_id: str = Field(min_length=1)
    snapshot_id: str = Field(min_length=1)
    canonical_section_type: CanonicalSectionType
    text: str = Field(min_length=1)
    char_start: int = Field(ge=0)
    char_end: int = Field(gt=0)
    span_hash: str = Field(min_length=1)
    source_document_type: SourceDocumentType
    source_path: str | None = None
    source_artifact_hash: str | None = None
    intermediate_artifact_path: str | None = None
    intermediate_artifact_hash: str | None = None
    extraction_artifact_id: str | None = None
    parser_name: str = "text_xml_normalizer"
    parser_version: str = "v1"
    normalizer_version: str = "v1"
    cutoff_visible: bool
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @property
    def span_id(self) -> str:
        return self.source_span_id

    @model_validator(mode="after")
    def validate_span_source(self) -> SourceSpan:
        if self.char_end <= self.char_start:
            raise ValueError("char_end must be greater than char_start")
        if self.source_document_type == "pdf_text_layer":
            raise ValueError("raw PDF text-layer artifacts cannot be source spans")
        if self.source_document_type == "grobid_tei_from_pdf" and not (
            self.extraction_artifact_id and self.intermediate_artifact_path
        ):
            raise ValueError("PDF-derived spans require a GROBID TEI artifact reference")
        return self


class AtomicClaim(TmmrModel):
    claim_id: str = Field(min_length=1)
    source_span_id: str = Field(
        min_length=1,
        validation_alias=AliasChoices("source_span_id", "span_id"),
        serialization_alias="source_span_id",
    )
    paper_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    claim_type: ClaimType
    claim_text: str = Field(min_length=1)
    claim_origin: Literal["author", "extractor", "curator"] = "extractor"
    subject_text: str = Field(min_length=1)
    relation_text: str = Field(min_length=1)
    object_text: str = Field(min_length=1)
    extraction_confidence: float = Field(ge=0.0, le=1.0)
    cutoff_visible: bool
    status: Literal["active", "merged", "conflicting", "retracted"] = "active"


class EvidenceRecord(TmmrModel):
    evidence_id: str = Field(min_length=1)
    source_span_id: str = Field(
        min_length=1,
        validation_alias=AliasChoices("source_span_id", "span_id"),
        serialization_alias="source_span_id",
    )
    evidence_type: EvidenceLevel
    method: str | None = None
    observed_signal: str = Field(min_length=1)
    measured_quantity: dict[str, Any] = Field(default_factory=dict)
    sample_context: str | None = None
    evidence_confidence: float = Field(ge=0.0, le=1.0)


class EvidenceLink(TmmrModel):
    evidence_link_id: str = Field(min_length=1)
    evidence_id: str = Field(min_length=1)
    claim_id: str | None = None
    mechanism_claim_id: str | None = None
    support_role: Literal["supports", "contradicts", "qualifies"] = "supports"
    evidence_level: EvidenceLevel
    rationale: str = Field(min_length=1)

    @model_validator(mode="after")
    def link_must_target_claim_or_mechanism(self) -> EvidenceLink:
        if not self.claim_id and not self.mechanism_claim_id:
            raise ValueError("EvidenceLink must target a claim or mechanism claim")
        return self


class MechanismNodeRef(TmmrModel):
    node_id: str = Field(min_length=1)
    node_type: str = Field(min_length=1)
    label: str = Field(min_length=1)

    @model_validator(mode="after")
    def evidence_nodes_are_not_mechanism_nodes(self) -> MechanismNodeRef:
        if self.node_type in {"Evidence", "EvidenceNode"}:
            raise ValueError("Evidence nodes cannot be mechanism claim endpoints")
        return self


class MechanismClaim(TmmrModel):
    mechanism_claim_id: str = Field(min_length=1)
    source_node: MechanismNodeRef
    target_node: MechanismNodeRef
    relation_type: RelationType
    effect_sign: Literal["positive", "negative", "mixed", "neutral", "unknown"] = "unknown"
    qualitative_strength: str | None = None
    condition_set_id: str | None = None
    spatial_location: str | None = None
    time_stage: str | None = None
    scale: str | None = None
    supporting_evidence_ids: list[str] = Field(default_factory=list)
    alternative_explanations: list[str] = Field(default_factory=list)
    hidden_variables: list[str] = Field(default_factory=list)
    source_claim_ids: list[str] = Field(min_length=1)
    source_span_ids: list[str] = Field(min_length=1)
    extraction_confidence: float = Field(ge=0.0, le=1.0)
    evidence_confidence: float = Field(ge=0.0, le=1.0)
    causal_confidence: float = Field(ge=0.0, le=1.0)
    status: Literal["active", "conflicting", "needs_review"] = "active"

    @property
    def source_node_id(self) -> str:
        return self.source_node.node_id

    @property
    def target_node_id(self) -> str:
        return self.target_node.node_id


class WikiParagraph(TmmrModel):
    paragraph_id: str = Field(min_length=1)
    wiki_page_id: str = Field(min_length=1)
    markdown_text: str = Field(min_length=1)
    claim_ids: list[str] = Field(default_factory=list)
    source_span_ids: list[str] = Field(default_factory=list)
    mechanism_claim_ids: list[str] = Field(default_factory=list)
    version: str = Field(default="v1", min_length=1)
    created_by_run_id: str = Field(min_length=1)

    @model_validator(mode="after")
    def asserted_paragraph_must_cite_memory(self) -> WikiParagraph:
        if not self.claim_ids and not self.mechanism_claim_ids:
            raise ValueError("WikiParagraph assertions require claim or mechanism citations")
        if self.claim_ids and not self.source_span_ids:
            raise ValueError("WikiParagraph claim citations require source_span_ids")
        return self


class WikiPage(TmmrModel):
    wiki_page_id: str = Field(min_length=1)
    page_type: Literal[
        "problem",
        "intervention",
        "mechanism",
        "evidence_method",
        "idea_hook",
    ]
    title: str = Field(min_length=1)
    paragraphs: list[WikiParagraph] = Field(default_factory=list)


class IdeaHook(TmmrModel):
    idea_hook_id: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    problem_text: str = Field(min_length=1)
    opportunity_text: str = Field(min_length=1)
    source_claim_ids: list[str] = Field(min_length=1)
    mechanism_claim_ids: list[str] = Field(default_factory=list)
    source_span_ids: list[str] = Field(min_length=1)
    cutoff_year: int = Field(ge=1800)
    score: float = Field(default=0.5, ge=0.0, le=1.0)


class IdeaCard(TmmrModel):
    idea_id: str = Field(min_length=1)
    cutoff_year: int = Field(ge=1800)
    domain: str = Field(min_length=1)
    problem: dict[str, Any]
    stress: str = Field(min_length=1)
    location: str = Field(min_length=1)
    material_system: str = Field(min_length=1)
    mechanism_hypothesis: dict[str, Any]
    intervention: dict[str, Any]
    evidence_basis: list[str] = Field(min_length=1)
    evidence_plan: list[str] = Field(min_length=1)
    controls: list[str] = Field(min_length=1)
    risks: list[str] = Field(min_length=1)
    supporting_claim_ids: list[str] = Field(min_length=1)
    supporting_mechanism_claim_ids: list[str] = Field(default_factory=list)
    generation_operators: list[str] = Field(min_length=1)
    novelty_at_cutoff: Literal["unknown", "likely_novel", "known"] = "unknown"
    review_status: Literal["draft", "validated", "rejected"] = "draft"

    @model_validator(mode="after")
    def require_mechanistic_idea(self) -> IdeaCard:
        if not self.mechanism_hypothesis or not self.intervention:
            raise ValueError("IdeaCard requires a problem-mechanism-intervention path")
        return self


class FutureIdeaObject(TmmrModel):
    future_idea_id: str = Field(min_length=1)
    work_family_id: str = Field(min_length=1)
    public_date: date
    source_span_ids: list[str] = Field(min_length=1)
    problem: dict[str, Any]
    stress: str = Field(min_length=1)
    material_system: str = Field(min_length=1)
    intervention: dict[str, Any]
    process: str | None = None
    mechanism_claims: list[str] = Field(default_factory=list)
    evidence_records: list[str] = Field(default_factory=list)
    claimed_novelty: str | None = None
    extraction_confidence: float = Field(ge=0.0, le=1.0)


class FutureIdeaCluster(TmmrModel):
    cluster_id: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    future_window: str = Field(min_length=1)
    centroid: dict[str, Any]
    member_future_idea_ids: list[str] = Field(min_length=1)


class MatchDecision(TmmrModel):
    match_id: str = Field(min_length=1)
    idea_id: str = Field(min_length=1)
    future_idea_id: str = Field(min_length=1)
    cluster_id: str = Field(min_length=1)
    problem_match: bool
    stress_match: bool
    material_system_match: bool
    intervention_family_match: bool
    process_match: bool
    location_match: bool
    mechanism_match: bool
    causal_subgraph_match: bool
    design_rule_match: bool
    evidence_plan_match: bool
    final_match_level: MatchLevel
    rationale: str = Field(min_length=1)
    judge_version: str = Field(default="fake-m0m5-v1", min_length=1)

    @model_validator(mode="after")
    def enforce_m4_threshold(self) -> MatchDecision:
        if self.final_match_level in {"M4", "M5"} and not (
            self.causal_subgraph_match or self.design_rule_match
        ):
            raise ValueError("M4+ matches require causal subgraph or design rule alignment")
        return self


class RunManifest(TmmrModel):
    benchmark_id: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    cutoff_year: int = Field(ge=1800)
    future_window: str = Field(min_length=1)
    visible_snapshot_id: str = Field(min_length=1)
    future_snapshot_id: str = Field(min_length=1)
    work_family_policy_version: str = Field(min_length=1)
    public_date_policy_version: str = Field(min_length=1)
    source_normalization_policy_version: str = Field(min_length=1)
    grobid_version: str | None = None
    retrieval_policy_version: str = Field(min_length=1)
    schema_version: SchemaVersion = "v1"
    prompt_versions: dict[str, str] = Field(default_factory=dict)
    model_versions: dict[str, str] = Field(default_factory=dict)
    idea_bank_id: str = Field(min_length=1)
    manifest_hash: str = Field(min_length=1)
    frozen_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AgentRunEnvelope(TmmrModel):
    run_id: str = Field(min_length=1)
    agent_role: RequesterAgentRole
    cutoff_year: int = Field(ge=1800)
    corpus_snapshot_id: str = Field(min_length=1)
    schema_version: SchemaVersion = "v1"
    prompt_version: str | None = None
    model_version: str | None = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievalRequest(TmmrModel):
    run_id: str = Field(min_length=1)
    requester_agent_role: RequesterAgentRole
    cutoff_year: int = Field(ge=1800)
    cutoff_date: date
    corpus_snapshot_id: str = Field(min_length=1)
    query_type: Literal[
        "source_spans",
        "atomic_claims",
        "mechanism_claims",
        "idea_hooks",
        "context_capsule",
    ]
    query_text: str = ""
    allowed_section_types: list[CanonicalSectionType] = Field(default_factory=list)
    max_results: int = Field(default=10, ge=1, le=100)
    evaluation_mode: bool = False


class RetrievalResult(TmmrModel):
    result_id: str = Field(min_length=1)
    object_type: Literal["source_span", "atomic_claim", "mechanism_claim", "idea_hook", "context"]
    cutoff_visible: bool
    work_family_id: str = Field(min_length=1)
    first_public_date: date
    source_span_ids: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)
    mechanism_claim_ids: list[str] = Field(default_factory=list)
    retrieval_policy_version: str = Field(min_length=1)
    visibility_proof: dict[str, Any]
    payload: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def result_must_prove_visibility(self) -> RetrievalResult:
        evaluator_future_access = bool(
            self.visibility_proof.get("evaluation_mode")
            and self.visibility_proof.get("future_target")
        )
        if not self.cutoff_visible and not evaluator_future_access:
            raise ValueError("retrieval results must be cutoff visible")
        if not self.visibility_proof:
            raise ValueError("retrieval results require visibility proof")
        return self
