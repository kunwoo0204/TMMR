# Future Matching Schema

## FutureIdeaObject

```yaml
future_idea_id:
work_family_id:
public_date:
source_span_ids:
problem:
stress:
material_system:
intervention:
process:
mechanism_claims:
evidence_records:
claimed_novelty:
extraction_confidence:
```

## MatchDecision

```yaml
match_id:
idea_id:
future_idea_id:
cluster_id:
problem_match:
stress_match:
material_system_match:
intervention_family_match:
process_match:
location_match:
mechanism_match:
causal_subgraph_match:
design_rule_match:
evidence_plan_match:
final_match_level:
rationale:
```

## Match levels

```text
M0 no match
M1 same broad problem
M2 same problem and intervention family
M3 same problem, intervention family, and plausible mechanism
M4 same causal subgraph or design principle
M5 near-exact material/process/location/condition alignment
```
