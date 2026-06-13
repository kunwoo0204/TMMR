param(
    [switch]$Fast,
    [switch]$Full,
    [switch]$NoType
)

$ErrorActionPreference = "Stop"

function Invoke-ProjectPython {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3.12 @args
    } else {
        & python @args
    }
}

if ($Fast) {
    Write-Host "[TMMR] Running fast checks..."
    Invoke-ProjectPython -m ruff check --no-cache pyproject.toml src tests scripts
    Invoke-ProjectPython -m pytest -q -p no:cacheprovider
    Invoke-ProjectPython .\scripts\check_no_banned_patterns.py
    exit 0
}

if ($Full) {
    Write-Host "[TMMR] Running full checks..."
    Invoke-ProjectPython -m ruff check --no-cache pyproject.toml src tests scripts
    if (-not $NoType) {
        Invoke-ProjectPython -m mypy --no-incremental --no-sqlite-cache src
    }
    Invoke-ProjectPython -m pytest -q -p no:cacheprovider
    Invoke-ProjectPython .\scripts\check_no_banned_patterns.py
    exit 0
}

Write-Host "Usage: .\scripts\run_checks.ps1 -Fast OR .\scripts\run_checks.ps1 -Full [-NoType]"
exit 1
