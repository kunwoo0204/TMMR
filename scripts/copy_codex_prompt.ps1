param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("preflight", "goal1", "goal2", "goal3", "review", "single")]
    [string]$Name
)

$ErrorActionPreference = "Stop"

$map = @{
    preflight = "prompts\codex\preflight_plan.txt"
    goal1 = "prompts\codex\goal1_foundation.txt"
    goal2 = "prompts\codex\goal2_extraction_ideas.txt"
    goal3 = "prompts\codex\goal3_eval_workflows.txt"
    review = "prompts\codex\review_architecture.txt"
    single = "prompts\codex\single_long_goal.txt"
}

$path = $map[$Name]
$text = Get-Content $path -Raw
$text | Set-Clipboard
Write-Host "Copied $Name prompt to clipboard from $path"
