$ErrorActionPreference = "Stop"

if (!(Get-Command codex -ErrorAction SilentlyContinue)) {
  Write-Host "Codex CLI was not found on PATH." -ForegroundColor Yellow
  Write-Host "Install or open a terminal where 'codex' works, then rerun this script."
  exit 0
}

try {
  codex features enable goals
  Write-Host "Requested enabling Codex goals feature." -ForegroundColor Green
} catch {
  Write-Host "Could not run 'codex features enable goals'. You can still paste /goal inside Codex CLI if available." -ForegroundColor Yellow
}

Write-Host "Start Codex from C:\TMMR with:" -ForegroundColor Cyan
Write-Host "  codex --sandbox workspace-write --ask-for-approval on-request" -ForegroundColor Cyan
