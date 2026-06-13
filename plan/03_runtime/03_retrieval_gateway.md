# Retrieval Gateway

The Retrieval Gateway enforces the temporal firewall and the source-span-only LLM input rule.

## It checks

```text
cutoff_year
corpus_snapshot_id
work_family.first_public_date
source_span.cutoff_visible
source_span.source_document_type
source_span.extraction_artifact_id when PDF-derived
agent_role permission
query_type permission
```

## Forbidden inside agent nodes

```text
direct external literature API calls
direct vector database calls
direct SQL queries
direct access to future target snapshots
raw PDF access
whole-paper prompt construction by default
```

## Allowed

```text
retrieval_gateway.search_spans(...)
retrieval_gateway.search_claims(...)
retrieval_gateway.get_problem_subgraph(...)
retrieval_gateway.get_idea_hooks(...)
```

Every retrieval result is logged with run_id, trace_id, policy_version, returned object ids, and source document type.

## Fail-closed cases

```text
source span has cutoff_visible=false
source span has source_document_type=pdf_text_layer
PDF-derived span lacks a GROBID TEI extraction_artifact_id
requested max context exceeds run policy
agent requests future snapshot object
```
