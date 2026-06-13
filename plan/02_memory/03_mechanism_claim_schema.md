# Mechanism Claim Schema

A mechanism claim is a reified causal object, not a bare edge.

```yaml
mechanism_claim_id:
source_node_id:
target_node_id:
relation_type:
effect_sign:
qualitative_strength:
condition_set_id:
spatial_location:
time_stage:
scale:
supporting_evidence_ids:
alternative_explanations:
hidden_variables:
source_claim_ids:
source_span_ids:
extraction_confidence:
evidence_confidence:
causal_confidence:
status:
```

## Relation types

```text
causes
increases
decreases
suppresses
enhances
stabilizes
destabilizes
enables
inhibits
correlates_with
has_no_observed_effect
mixed_effect
nonmonotonic_effect
```

## Mechanism graph

The mechanism graph is stored as tables. Graph exports are generated views.
