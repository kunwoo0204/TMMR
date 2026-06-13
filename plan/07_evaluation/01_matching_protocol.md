# Matching Protocol

## Steps

```text
1. Generate embeddings for idea cards and future idea objects.
2. Retrieve a bounded set of plausible pairs.
3. Score each pair with decomposed M0-M5 subquestions.
4. Apply threshold rules for M3, M4, and M5.
5. Calibrate with adversarial negative pairs.
6. Human-audit a fixed sample.
```

## Threshold rules

```text
M3 requires problem/stress + intervention family + plausible mechanism.
M4 requires causal subgraph or design principle alignment.
M5 requires near-exact material/process/location/condition alignment.
```
