# Codex CLI Goals for TMMR

Use these from PowerShell with Codex CLI.

## Copy prompts to clipboard

```powershell
.\scripts\copy_codex_prompt.ps1 -Name preflight
.\scripts\copy_codex_prompt.ps1 -Name goal1
.\scripts\copy_codex_prompt.ps1 -Name goal2
.\scripts\copy_codex_prompt.ps1 -Name goal3
.\scripts\copy_codex_prompt.ps1 -Name review
```

Then paste into the Codex CLI session.

## Recommended sequence

1. preflight
2. goal1
3. review
4. manual checks
5. goal2
6. review
7. manual checks
8. goal3
9. review
10. final checks

## Goal 1

See `prompts/codex/goal1_foundation.txt`.

## Goal 2

See `prompts/codex/goal2_extraction_ideas.txt`.

## Goal 3

See `prompts/codex/goal3_eval_workflows.txt`.

## Single long goal

Use only if you want minimal involvement and accept more risk. See `prompts/codex/single_long_goal.txt`.
