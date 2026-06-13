# Database Tables

## Corpus

```sql
papers(paper_id, doi, title, abstract, venue, publication_year, openalex_id, arxiv_id, created_at);
work_families(work_family_id, canonical_title, first_public_date, first_public_date_confidence, audit_status);
work_family_members(work_family_id, paper_id, version_type, merge_confidence, merge_reason);
source_public_dates(date_id, paper_id, work_family_id, source, date_type, date_value, confidence, raw_record_hash, harvested_at, usable_for_cutoff);
corpus_snapshots(snapshot_id, domain, cutoff_year, cutoff_date, build_version, frozen, manifest_hash);
corpus_snapshot_members(snapshot_id, work_family_id, paper_id, visibility_status, inclusion_reason);
```

## Source artifacts, sections, and spans

```sql
raw_source_documents(
  raw_document_id,
  paper_id,
  work_family_id,
  document_type,
  storage_path,
  content_hash,
  source,
  acquired_at,
  extraction_status
);

text_extraction_artifacts(
  extraction_artifact_id,
  raw_document_id,
  paper_id,
  work_family_id,
  extractor_name,
  extractor_version,
  output_document_type,
  output_storage_path,
  output_hash,
  text_coverage_score,
  section_quality_score,
  status,
  created_at
);

paper_sections(
  section_id,
  paper_id,
  work_family_id,
  raw_document_id,
  extraction_artifact_id,
  canonical_section_type,
  original_heading,
  text_hash,
  char_start,
  char_end,
  confidence
);

source_spans(
  span_id,
  paper_id,
  work_family_id,
  section_id,
  snapshot_id,
  text,
  char_start,
  char_end,
  span_hash,
  source_document_type,
  source_artifact_hash,
  extraction_artifact_id,
  cutoff_visible
);
```

Allowed `raw_source_documents.document_type` values:

```text
openalex_abstract
crossref_metadata
arxiv_metadata
arxiv_text
s2orc_json
jats_xml
tei_xml
plain_text
markdown
pdf_text_layer
```

MVP does not store OCR-derived text as generation-visible source spans.

## Memory

```sql
atomic_claims(claim_id, span_id, paper_id, work_family_id, claim_type, claim_text, claim_origin, extraction_confidence, status);
evidence_records(evidence_id, span_id, evidence_type, method, observed_signal, measured_quantity_json, evidence_confidence);
mechanism_claims(mechanism_claim_id, source_node_id, target_node_id, relation_type, effect_sign, condition_set_id, spatial_location, time_stage, scale, extraction_confidence, evidence_confidence, causal_confidence, status);
mechanism_claim_sources(mechanism_claim_id, claim_id, span_id);
mechanism_claim_evidence(mechanism_claim_id, evidence_id, support_role, evidence_level, rationale);
```

## Ideas and evaluation

```sql
idea_cards(idea_id, cutoff_year, domain, problem_json, mechanism_hypothesis_json, intervention_json, evidence_plan_json, controls_json, risk_json, status);
idea_card_sources(idea_id, claim_id, mechanism_claim_id, span_id);
frozen_idea_banks(idea_bank_id, cutoff_year, corpus_snapshot_id, frozen_at, manifest_hash);
future_idea_objects(future_idea_id, work_family_id, source_span_ids_json, problem_json, intervention_json, mechanism_json, evidence_json);
future_idea_clusters(cluster_id, domain, future_window, centroid_json, member_future_idea_ids_json);
match_decisions(match_id, idea_id, future_idea_id, cluster_id, match_level, subscore_json, rationale, judge_version);
benchmark_manifests(benchmark_id, domain, cutoff_year, visible_snapshot_id, future_snapshot_id, idea_bank_id, metric_version, manifest_hash);
leakage_audits(audit_id, benchmark_id, audit_type, target_object_type, target_object_id, status, severity, evidence_json);
```
