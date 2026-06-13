param(
    [switch]$Fast,
    [switch]$Full,
    [switch]$NoType
)

$ErrorActionPreference = "Stop"

if ($Fast) {
    Write-Host "[TMMR] Running fast checks..."
    ruff check .
    pytest -q
    python .\scripts\check_no_banned_patterns.py
    exit 0
}

if ($Full) {
    Write-Host "[TMMR] Running full checks..."
    ruff check .
    if (-not $NoType) {
        mypy src
    }
    pytest -q
    python .\scripts\check_no_banned_patterns.py
    exit 0
}

Write-Host "Usage: .\scripts\run_checks.ps1 -Fast OR .\scripts\run_checks.ps1 -Full [-NoType]"
exit 1
