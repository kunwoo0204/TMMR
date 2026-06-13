param(
  [string]$Message = "TMMR checkpoint"
)
$ErrorActionPreference = "Stop"
Set-Location "C:\TMMR"
if (!(Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Host "git not found. Skipping checkpoint." -ForegroundColor Yellow
  exit 0
}

git status --short
$changes = git status --porcelain
if ([string]::IsNullOrWhiteSpace($changes)) {
  Write-Host "No changes to commit." -ForegroundColor Yellow
  exit 0
}

git add .
git commit -m $Message
Write-Host "Committed checkpoint: $Message" -ForegroundColor Green
