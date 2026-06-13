# System Goal

TMMR builds a time-machine benchmark for research idea generation in materials science.

For cutoff year `t`, the system sees only literature whose work family was publicly available on or before `t-12-31`. It generates many structured research idea cards. The evaluator then checks how many future idea clusters from `t+1 ... t+h` are covered.

The system does not try to predict one exact paper title. It measures future idea-space coverage.

## Non-negotiable output unit

The output is not a paper draft. The output is a structured idea card:

```yaml
idea_id:
cutoff_year:
domain:
problem:
stress:
location:
material_system:
mechanism_hypothesis:
intervention_family:
example_materials_or_processes:
evidence_plan:
controls:
risks:
supporting_claim_ids:
generation_trace:
```
