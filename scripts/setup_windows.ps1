param(
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"

Write-Host "[TMMR] Checking bootstrap files..."
python .\scripts\verify_bootstrap.py

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "[TMMR] Git not found. Install Git for Windows, then re-run." -ForegroundColor Yellow
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "[TMMR] Python not found. Install Python 3.11+ and re-run." -ForegroundColor Yellow
    exit 1
}

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    if ($SkipInstall) {
        Write-Host "[TMMR] uv not found, but SkipInstall was set." -ForegroundColor Yellow
    } else {
        Write-Host "[TMMR] Installing uv..."
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
        Write-Host "[TMMR] uv installed. Restart PowerShell if uv is not on PATH." -ForegroundColor Yellow
    }
}

if (-not (Get-Command codex -ErrorAction SilentlyContinue)) {
    Write-Host "[TMMR] Codex CLI not found. Install/enable Codex CLI, then run 'codex' from C:\TMMR." -ForegroundColor Yellow
}

Write-Host "[TMMR] Setup check complete."
