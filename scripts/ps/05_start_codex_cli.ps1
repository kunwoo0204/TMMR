$ErrorActionPreference = "Stop"
Set-Location "C:\TMMR"
if (!(Get-Command codex -ErrorAction SilentlyContinue)) {
  Write-Host "Codex CLI not found. Install Codex CLI or ensure it is on PATH." -ForegroundColor Red
  exit 1
}
codex --sandbox workspace-write --ask-for-approval on-request
