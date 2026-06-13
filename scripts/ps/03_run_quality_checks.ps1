$ErrorActionPreference = "Continue"
Set-Location "C:\TMMR"
$failed = $false

function Run-Check($Name, $Command) {
  Write-Host "`n=== $Name ===" -ForegroundColor Cyan
  Invoke-Expression $Command
  if ($LASTEXITCODE -ne 0) {
    Write-Host "$Name failed with exit code $LASTEXITCODE" -ForegroundColor Red
    $script:failed = $true
  }
}

if (Get-Command ruff -ErrorAction SilentlyContinue) { Run-Check "ruff" "ruff check ." }
elseif (Get-Command uv -ErrorAction SilentlyContinue) { Run-Check "ruff" "uv run ruff check ." }
else { Write-Host "Skipping ruff: command not found." -ForegroundColor Yellow }

if (Get-Command mypy -ErrorAction SilentlyContinue) { Run-Check "mypy" "mypy src" }
elseif (Get-Command uv -ErrorAction SilentlyContinue) { Run-Check "mypy" "uv run mypy src" }
else { Write-Host "Skipping mypy: command not found." -ForegroundColor Yellow }

if (Get-Command pytest -ErrorAction SilentlyContinue) { Run-Check "pytest" "pytest -q" }
elseif (Get-Command uv -ErrorAction SilentlyContinue) { Run-Check "pytest" "uv run pytest -q" }
else { Write-Host "Skipping pytest: command not found." -ForegroundColor Yellow }

if (Test-Path "scripts\check_no_banned_patterns.py") { Run-Check "banned pattern check" "python scripts\check_no_banned_patterns.py" }

if ($failed) { exit 1 }
Write-Host "All available quality checks passed or were skipped because tools are not installed." -ForegroundColor Green
