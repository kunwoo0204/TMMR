# Memory Query API

All agents read memory through this API. Direct database reads from agent nodes are disallowed.

## Query types

```text
search_spans
search_claims
search_mechanism_claims
get_problem_subgraph
get_intervention_paths
get_idea_hooks
get_wiki_page
```

## Required request fields

```yaml
run_id:
agent_role:
cutoff_year:
corpus_snapshot_id:
query_type:
query_text:
allowed_section_types:
max_results:
```

## Required response fields

```yaml
result_id:
cutoff_visible:
work_family_id:
first_public_date:
span_ids:
claim_ids:
mechanism_claim_ids:
retrieval_policy_version:
```

The API must fail closed if visibility cannot be proven.
