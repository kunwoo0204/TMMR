# TMMR Implementation Status

Codex must update this file after each meaningful checkpoint.

## Current milestone

M2

## Completed milestones

M0. Repository bootstrap
M1. Core Pydantic schemas

## Latest test results

- `python -m pytest -q tests\test_schemas.py` passed.
- `python -m ruff check --no-cache pyproject.toml src tests scripts\*.py` passed.
- `python -m mypy --no-incremental --no-sqlite-cache src` passed.
- `.\scripts\run_checks.ps1 -Fast` passed.

## Current blockers

None.

## Next action

Start M2 database schema from `plan/05_schemas/01_database_tables.md`.

## Change log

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
