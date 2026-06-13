# Observability and Cost Control

## Trace fields

```yaml
run_id:
workflow_id:
activity_id:
agent_role:
cutoff_year:
corpus_snapshot_id:
prompt_version:
model_version:
schema_version:
input_hash:
output_hash:
token_usage:
cost_usd:
```

## Budget gates

```text
max_total_cost_usd
max_total_tokens
max_source_spans
max_claims
max_idea_cards
max_future_match_pairs
```

## Caching

Cache keys include:

```text
source_span_hash
prompt_version
schema_version
model_version
```

The same extraction call with the same cache key is never rerun.
