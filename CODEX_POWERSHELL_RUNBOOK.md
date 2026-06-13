# TMMR Codex PowerShell Runbook

This runbook is for running Codex CLI from `C:\TMMR` when the Codex app does not expose `/goal`.

## Directory assumption

```text
C:\TMMR
  plan\
    00_overview\
    ...
    09_appendix\
    README.md
    IMPLEMENTATION_SUMMARY.md
```

## One-time setup

Run PowerShell as a normal user, not Administrator unless installation requires it.

```powershell
cd C:\TMMR
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
.\scripts\ps\00_verify_tmmr_layout.ps1
.\scripts\ps\01_prepare_python_project.ps1
.\scripts\ps\02_enable_codex_goals.ps1
```

Then start Codex CLI:

```powershell
cd C:\TMMR
codex --sandbox workspace-write --ask-for-approval on-request
```

Inside Codex, paste `prompts/codex/00_preflight_plan.txt` first.

## Goal sequence

Use goals in three blocks:

1. `prompts/codex/01_goal_foundation_M0_M5.txt`
2. `prompts/codex/02_goal_extraction_idea_M6_M8.txt`
3. `prompts/codex/03_goal_eval_workflow_M9_M12.txt`

After each goal completes, exit or pause Codex and run:

```powershell
.\scripts\ps\03_run_quality_checks.ps1
.\scripts\ps\04_git_checkpoint.ps1 -Message "Complete milestone block"
```

## If Codex gets blocked

Inside Codex:

```text
/goal
/status
```

Then inspect `STATUS.md`. If the blocker is about real APIs or external services, keep fake mode enabled and ask Codex to continue with fake tests.

## Strong rule

Do not ask Codex to implement the whole repository in a single vague instruction. Use the three goal files.
