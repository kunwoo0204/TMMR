# Acceptance Tests

## Data tests

```text
all source_spans have valid work_family_id
all visible spans satisfy first_public_date <= cutoff_date
no generation query returns future snapshot objects
all claims have span_id
all idea cards have supporting_claim_ids
no source_span uses raw pdf_text_layer as its LLM input source
PDF-derived spans point to a GROBID TEI extraction artifact
```

## Runtime tests

```text
Temporal workflow can resume after worker failure
LangGraph node output fails closed on invalid schema
RetrievalGateway blocks direct future access
RetrievalGateway blocks raw PDF artifacts from LLM calls
Langfuse trace records token and cost data
frozen idea bank manifest hash is stable
```

## Evaluation tests

```text
M4 requires causal_subgraph_match
novel coverage excludes pre-cutoff known ideas
cluster coverage is computed before paper-level recall
high-severity leakage audit blocks publication
```
