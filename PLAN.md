# TMMR Implementation Plan Entry Point

The implementation blueprint is already present under `plan/`.

Codex must use the documents in `plan/` as the source of implementation requirements, while obeying the simplified implementation rules in AGENTS.md.

## Files to read first

1. AGENTS.md
2. PLAN.md
3. ROADMAP.md
4. TESTING.md
5. STATUS.md
6. plan/README.md
7. plan/IMPLEMENTATION_SUMMARY.md
8. plan/00_overview/01_minimal_architecture.md
9. plan/00_overview/02_invariants.md
10. plan/05_schemas/00_schema_index.md

## Project objective

Build a minimal tested TMMR vertical slice:

```text
work_family
  -> cutoff-visible paper text/XML/TEI record
  -> source spans
  -> atomic claims
  -> evidence records
  -> mechanism claims
  -> idea hooks
  -> idea cards
  -> frozen idea bank
  -> future idea objects
  -> future idea clusters
  -> M0-M5 matching
  -> metrics
```

## Implementation rule

The goal is not to implement every nice-to-have in the blueprint. The goal is to implement the minimal runtime that preserves the core scientific benchmark invariants.

Use only the approved stack in AGENTS.md.
