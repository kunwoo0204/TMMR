# Pydantic Model Skeletons

```python
from pydantic import BaseModel, Field, model_validator
from typing import Literal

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

class RawSourceDocument(BaseModel):
    raw_document_id: str
    paper_id: str
    work_family_id: str
    document_type: SourceDocumentType
    storage_path: str
    content_hash: str
    extraction_status: str = "pending"

class TextExtractionArtifact(BaseModel):
    extraction_artifact_id: str
    raw_document_id: str
    extractor_name: Literal["none", "text_xml_normalizer", "grobid"]
    extractor_version: str | None = None
    output_document_type: SourceDocumentType
    output_storage_path: str
    output_hash: str
    text_coverage_score: float | None = Field(default=None, ge=0, le=1)
    section_quality_score: float | None = Field(default=None, ge=0, le=1)
    status: str

class SourceSpan(BaseModel):
    span_id: str
    paper_id: str
    work_family_id: str
    section_id: str
    snapshot_id: str
    canonical_section_type: str
    text: str
    char_start: int
    char_end: int
    span_hash: str
    source_document_type: SourceDocumentType
    extraction_artifact_id: str | None = None
    cutoff_visible: bool

    @model_validator(mode="after")
    def forbid_raw_pdf_as_span(self):
        if self.source_document_type == "pdf_text_layer":
            raise ValueError("Raw PDF cannot be a SourceSpan. Use grobid_tei_from_pdf after extraction.")
        return self

class AtomicClaim(BaseModel):
    claim_id: str
    span_id: str
    claim_type: str
    claim_text: str
    extraction_confidence: float = Field(ge=0, le=1)
    cutoff_visible: bool

class EvidenceRecord(BaseModel):
    evidence_id: str
    span_id: str
    evidence_type: str
    method: str | None = None
    observed_signal: str
    evidence_confidence: float = Field(ge=0, le=1)

class MechanismClaim(BaseModel):
    mechanism_claim_id: str
    source_node_id: str
    target_node_id: str
    relation_type: str
    effect_sign: str | None = None
    spatial_location: str | None = None
    time_stage: str | None = None
    scale: str | None = None
    source_claim_ids: list[str]
    source_span_ids: list[str]
    evidence_ids: list[str] = []
    causal_confidence: float = Field(ge=0, le=1)

class IdeaCard(BaseModel):
    idea_id: str
    cutoff_year: int
    domain: str
    problem: dict
    mechanism_hypothesis: dict
    intervention: dict
    evidence_plan: list[str]
    controls: list[str]
    risks: list[str]
    supporting_claim_ids: list[str]
    generation_operators: list[str]
```
