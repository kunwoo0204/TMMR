# TMMR Testing Contract for PowerShell

Codex must run the relevant tests after each milestone and fix failures before continuing.

## Preferred PowerShell commands

Fast check:

```powershell
.\scripts\run_checks.ps1 -Fast
```

Full check:

```powershell
.\scripts\run_checks.ps1 -Full
```

Banned-pattern check:

```powershell
python .\scripts\check_no_banned_patterns.py
```

Bootstrap check:

```powershell
python .\scripts\verify_bootstrap.py
```

## Direct commands if scripts are unavailable

```powershell
ruff check .
mypy src
pytest -q
python .\scripts\check_no_banned_patterns.py
```

## Synthetic vertical slice command

Codex must implement this command by M12:

```powershell
python -m tmmr.cli.run_synthetic_vertical_slice `
  --fixture-dir tests\fixtures\synthetic_psc `
  --cutoff-year 2020 `
  --future-window 2021:2021 `
  --output-dir artifacts\runs\synthetic_psc_2020
```

## Test policy

- Unit tests must not call external APIs.
- LLM-dependent code must have fake mode.
- GROBID-dependent tests must be skipped unless GROBID_URL is set.
- Langfuse-dependent tests must use a fake client by default.
- Temporal tests must use mocks until infrastructure is configured.
- If a test fails, Codex must inspect the failure, patch the smallest responsible code, and rerun the failing test.
- Codex may run the full suite after local fixes pass.
- Codex must not move to the next milestone while relevant tests are failing.
