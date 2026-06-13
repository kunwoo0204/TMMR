# Claim and Evidence Schema

## AtomicClaim

```yaml
claim_id:
span_id:
paper_id:
work_family_id:
claim_type:
claim_text:
claim_origin:
subject_text:
relation_text:
object_text:
extraction_confidence:
cutoff_visible:
status:
```

## Claim types

```text
problem_claim
intervention_claim
processing_claim
structure_claim
property_claim
mechanism_claim
performance_claim
reliability_claim
limitation_claim
future_work_claim
contradiction_claim
```

## EvidenceRecord

```yaml
evidence_id:
span_id:
evidence_type:
method:
observed_signal:
measured_quantity:
sample_context:
evidence_confidence:
```

## Evidence level

```text
author_claim_only
contains_method_reference
contains_numeric_result
indirect_supporting
direct_measurement
contradictory
ambiguous
requires_full_text_validation
```

## Rule

A conclusion sentence claiming a mechanism is not automatically direct evidence. It is stored as an author claim unless the span contains measurement or validation details.
