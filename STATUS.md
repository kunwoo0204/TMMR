# TMMR Implementation Status

Codex must update this file after each meaningful checkpoint.

## Current milestone

M3

## Completed milestones

M0. Repository bootstrap
M1. Core Pydantic schemas
M2. Database schema

## Latest test results

- `python -m pytest -q -p no:cacheprovider tests\test_storage.py` passed.
- `python -m ruff check --no-cache src tests\test_storage.py alembic` passed.
- `python -m mypy --no-incremental --no-sqlite-cache src` passed.
- `.\scripts\run_checks.ps1 -Fast` passed.

## Current blockers

None.

## Next action

Start M3 text/XML/PDF-text-layer ingestion from `plan/01_corpus/02_text_xml_pdf_ingestion.md`.

## Change log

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
