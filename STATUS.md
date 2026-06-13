# TMMR Implementation Status

Codex must update this file after each meaningful checkpoint.

## Current milestone

Complete

## Completed milestones

M0. Repository bootstrap
M1. Core Pydantic schemas
M2. Database schema
M3. Text/XML/PDF-text-layer ingestion
M4. Work-family and cutoff policy
M5. RetrievalGateway
M6. Claim/evidence/mechanism extraction
M7. Memory update and idea hooks
M8. Minimal idea generation
M9. Future idea matching
M10. Temporal workflows
M11. Langfuse observability
M12. Synthetic end-to-end vertical slice

## Latest test results

- `python -m tmmr.cli.run_synthetic_vertical_slice --fixture-dir tests\fixtures\synthetic_psc --cutoff-year 2020 --future-window 2021:2021 --output-dir artifacts\runs\synthetic_psc_2020` passed.
- `ruff check .` passed.
- `mypy src` passed.
- `pytest -q` passed.
- `python .\scripts\check_no_banned_patterns.py` passed.

## Current blockers

None.

## Next action

M0 through M12 complete. No remaining implementation milestones.

## Change log

### M12 synthetic end-to-end vertical slice

- Milestone: M12 complete
- Files changed:
  - `src/tmmr/synthetic.py`
  - `src/tmmr/cli/__init__.py`
  - `src/tmmr/cli/run_synthetic_vertical_slice.py`
  - `pyproject.toml`
  - `tests/fixtures/synthetic_psc/papers.jsonl`
  - `tests/test_synthetic_vertical_slice.py`
  - `STATUS.md`
- Output artifacts:
  - `artifacts\runs\synthetic_psc_2020\run_manifest.json`
  - `artifacts\runs\synthetic_psc_2020\source_spans.jsonl`
  - `artifacts\runs\synthetic_psc_2020\claims.jsonl`
  - `artifacts\runs\synthetic_psc_2020\mechanism_claims.jsonl`
  - `artifacts\runs\synthetic_psc_2020\idea_hooks.jsonl`
  - `artifacts\runs\synthetic_psc_2020\idea_cards.jsonl`
  - `artifacts\runs\synthetic_psc_2020\future_idea_objects.jsonl`
  - `artifacts\runs\synthetic_psc_2020\match_decisions.jsonl`
  - `artifacts\runs\synthetic_psc_2020\metrics.json`
- Artifact counts:
  - source spans: 20
  - claims: 20
  - mechanism claims: 20
  - idea hooks: 20
  - idea cards: 16
  - future idea objects: 5
  - match decisions: 80
- Metrics:
  - cluster_coverage_M3: 1.0
  - cluster_coverage_M4: 1.0
  - novel_cluster_coverage_M3: 1.0
  - novel_cluster_coverage_M4: 1.0
- Tests run:
  - `python -m tmmr.cli.run_synthetic_vertical_slice --fixture-dir tests\fixtures\synthetic_psc --cutoff-year 2020 --future-window 2021:2021 --output-dir artifacts\runs\synthetic_psc_2020`
  - `python -m pytest tests\test_synthetic_vertical_slice.py -q -p no:cacheprovider`
  - `python -m ruff check --no-cache src\tmmr\synthetic.py src\tmmr\cli\run_synthetic_vertical_slice.py tests\test_synthetic_vertical_slice.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src\tmmr\synthetic.py src\tmmr\cli\run_synthetic_vertical_slice.py tests\test_synthetic_vertical_slice.py`
  - `ruff check .`
  - `mypy src`
  - `pytest -q`
  - `python .\scripts\check_no_banned_patterns.py`
- Self-review: passed against AGENTS.md invariants; fake modes are default, generation uses cutoff-visible RetrievalGateway outputs, future records enter only evaluation, and raw PDF-layer artifacts remain blocked before source spans.
- Result: pass
- Remaining issues: none
- Next: none

### M11 Langfuse observability

- Milestone: M11 complete
- Files changed:
  - `src/tmmr/observability.py`
  - `tests/test_observability.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_observability.py`
  - `python -m ruff check --no-cache src tests\test_observability.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: real Langfuse client is not configured locally; fake client mode is default and covered by tests.
- Next: implement M12 synthetic vertical slice

### M10 Temporal workflows

- Milestone: M10 complete
- Files changed:
  - `src/tmmr/workflows.py`
  - `tests/test_workflows.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_workflows.py`
  - `python -m ruff check --no-cache src tests\test_workflows.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: Temporal runtime package is not installed locally; M10 uses deterministic workflow facades and mocked idempotent activities for unit coverage.
- Next: implement M11 Langfuse fake observability

### M9 future idea matching

- Milestone: M9 complete
- Files changed:
  - `src/tmmr/evaluation.py`
  - `tests/test_evaluation.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest tests\test_evaluation.py -q -p no:cacheprovider`
  - `python -m ruff check --no-cache src\tmmr\evaluation.py tests\test_evaluation.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src\tmmr\evaluation.py tests\test_evaluation.py`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: none
- Next: implement M10 deterministic workflow classes and idempotent mocked activities

### M8 minimal idea generation

- Milestone: M8 complete
- Files changed:
  - `src/tmmr/idea_generation.py`
  - `tests/test_idea_generation.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_idea_generation.py`
  - `python -m ruff check --no-cache src tests\test_idea_generation.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `python .\scripts\check_no_banned_patterns.py`
  - `.\scripts\run_checks.ps1 -Fast`
- Self-review: passed against AGENTS.md invariants for RetrievalGateway-only generation access and future-data isolation.
- Result: pass
- Remaining issues: none
- Next: implement M9 future idea matching

### M7 memory update and idea hooks

- Milestone: M7 complete
- Files changed:
  - `src/tmmr/memory.py`
  - `src/tmmr/schemas.py`
  - `tests/test_ingestion.py`
  - `tests/test_memory.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest tests\test_memory.py -q -p no:cacheprovider`
  - `python -m ruff check --no-cache src\tmmr\memory.py tests\test_memory.py src\tmmr\schemas.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src\tmmr\memory.py tests\test_memory.py src\tmmr\schemas.py`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: none
- Next: implement M8 minimal idea generation graph and self-review

### M6 claim/evidence/mechanism extraction

- Milestone: M6 complete
- Files changed:
  - `src/tmmr/extraction.py`
  - `tests/test_extraction.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_extraction.py`
  - `python -m ruff check --no-cache src tests\test_extraction.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: none
- Next: implement M7 memory update and idea hooks

### M5 RetrievalGateway

- Milestone: M5 complete
- Files changed:
  - `src/tmmr/retrieval.py`
  - `tests/test_retrieval_gateway.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_retrieval_gateway.py`
  - `python -m ruff check --no-cache src tests\test_retrieval_gateway.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `python .\scripts\check_no_banned_patterns.py`
  - `.\scripts\run_checks.ps1 -Fast`
- Self-review: passed against AGENTS.md invariants for raw PDF handling, source-span grounding, future access, and repository-only database session use.
- Result: pass
- Remaining issues: none
- Next: implement M6 extraction agents

### M4 work-family and cutoff policy

- Milestone: M4 complete
- Files changed:
  - `src/tmmr/policy.py`
  - `src/tmmr/ingestion.py`
  - `tests/test_cutoff_policy.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_cutoff_policy.py tests\test_ingestion.py`
  - `python -m ruff check --no-cache src tests\test_cutoff_policy.py tests\test_ingestion.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: none
- Next: implement M5 RetrievalGateway

### M3 text/XML/PDF-text-layer ingestion

- Milestone: M3 complete
- Files changed:
  - `src/tmmr/ingestion.py`
  - `tests/test_ingestion.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_ingestion.py`
  - `python -m ruff check --no-cache src tests\test_ingestion.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: none
- Next: implement M4 work-family and cutoff policy

### M2 database schema

- Milestone: M2 complete
- Files changed:
  - `src/tmmr/storage.py`
  - `alembic.ini`
  - `alembic/env.py`
  - `alembic/versions/0001_initial.py`
  - `tests/test_storage.py`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q -p no:cacheprovider tests\test_storage.py`
  - `python -m ruff check --no-cache src tests\test_storage.py alembic`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: file-backed SQLite writes are blocked by the sandbox, so the Alembic proof uses `sqlite:///:memory:`; real `DATABASE_URL` upgrades remain wired through Alembic.
- Next: implement M3 ingestion loaders and source span builder

### M1 core Pydantic schemas

- Milestone: M1 complete
- Files changed:
  - `pyproject.toml`
  - `src/tmmr/schemas.py`
  - `tests/test_schemas.py`
  - `scripts/run_checks.ps1`
  - `STATUS.md`
- Tests run:
  - `python -m pytest -q tests\test_schemas.py`
  - `python -m ruff check --no-cache pyproject.toml src tests scripts\*.py`
  - `python -m mypy --no-incremental --no-sqlite-cache src`
  - `.\scripts\run_checks.ps1 -Fast`
- Result: pass
- Remaining issues: none
- Next: implement M2 database schema, Alembic baseline, and core repositories

### M0 repository bootstrap

- Milestone: M0 complete
- Files changed:
  - `pyproject.toml`
  - `src/tmmr/__init__.py`
  - `src/tmmr/py.typed`
  - `tests/test_bootstrap.py`
  - `scripts/verify_bootstrap.py`
  - `scripts/run_checks.ps1`
  - `STATUS.md`
- Tests run:
  - `py -3.12 .\scripts\verify_bootstrap.py`
  - `.\scripts\run_checks.ps1 -Fast`
  - `.\scripts\run_checks.ps1 -Full`
- Result: pass
- Remaining issues: none
- Next: implement M1 core Pydantic schemas

### Initial

- Milestone: M0 pending
- Files changed: bootstrap files added
- Tests run: none
- Result: pending
- Remaining issues: none
- Next: Codex preflight
