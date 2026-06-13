# PowerShell + Codex CLI Guide for TMMR

This guide assumes the project is located at `C:\TMMR` and the implementation blueprint is under `C:\TMMR\plan`.

## 1. Verify bootstrap

```powershell
cd C:\TMMR
python .\scripts\verify_bootstrap.py
```

## 2. Check tools

```powershell
git --version
python --version
codex --version
```

If `codex` is unavailable, install or enable Codex CLI according to OpenAI documentation.

## 3. Optional setup check

```powershell
.\scripts\setup_windows.ps1
```

## 4. Start Codex CLI

```powershell
cd C:\TMMR
codex
```

## 5. Enable goals if needed

Inside Codex or PowerShell depending on your installation:

```text
codex features enable goals
```

If `/goal` is not available in the app, use Codex CLI from PowerShell.

## 6. Preflight

From another PowerShell window:

```powershell
cd C:\TMMR
.\scripts\copy_codex_prompt.ps1 -Name preflight
```

Paste into Codex CLI.

## 7. Run Goal 1

```powershell
.\scripts\copy_codex_prompt.ps1 -Name goal1
```

Paste into Codex CLI.

## 8. Manual check after Goal 1

```powershell
.\scripts\run_checks.ps1 -Full
```

If tests pass:

```powershell
git add .
git commit -m "Implement TMMR foundation through M5"
```

Then run review:

```powershell
.\scripts\copy_codex_prompt.ps1 -Name review
```

## 9. Run Goal 2

```powershell
.\scripts\copy_codex_prompt.ps1 -Name goal2
```

Paste into Codex CLI.

After completion:

```powershell
.\scripts\run_checks.ps1 -Full
git add .
git commit -m "Implement extraction memory and idea generation through M8"
```

## 10. Run Goal 3

```powershell
.\scripts\copy_codex_prompt.ps1 -Name goal3
```

Paste into Codex CLI.

After completion:

```powershell
.\scripts\run_checks.ps1 -Full
python -m tmmr.cli.run_synthetic_vertical_slice `
  --fixture-dir tests\fixtures\synthetic_psc `
  --cutoff-year 2020 `
  --future-window 2021:2021 `
  --output-dir artifacts\runs\synthetic_psc_2020

git add .
git commit -m "Complete TMMR synthetic vertical slice"
```

## 11. If Codex gets stuck

Ask in Codex:

```text
/goal
```

Then inspect `STATUS.md`. If the blocker is external API related, tell Codex:

```text
Do not require real external APIs for unit tests. Add fake mode or skip integration tests unless the relevant environment variable is set. Continue with fake mode.
```

## 12. If Codex adds forbidden components

Tell Codex:

```text
Stop. This violates AGENTS.md. Remove the unapproved dependency and solve the task using the approved stack only. Update STATUS.md and rerun the relevant tests.
```
