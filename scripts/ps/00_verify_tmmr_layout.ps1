$ErrorActionPreference = "Stop"
$root = "C:\TMMR"
if (!(Test-Path $root)) { throw "C:\TMMR does not exist." }
Set-Location $root
$required = @(
  "plan",
  "plan\README.md",
  "plan\IMPLEMENTATION_SUMMARY.md",
  "plan\00_overview",
  "plan\01_corpus",
  "plan\02_memory",
  "plan\03_runtime",
  "plan\04_agents",
  "plan\05_schemas",
  "plan\06_loops",
  "plan\07_evaluation",
  "plan\08_mvp"
)
$missing = @()
foreach ($p in $required) {
  if (!(Test-Path $p)) { $missing += $p }
}
if ($missing.Count -gt 0) {
  Write-Host "Missing required TMMR plan files/folders:" -ForegroundColor Red
  $missing | ForEach-Object { Write-Host " - $_" -ForegroundColor Red }
  exit 1
}
Write-Host "TMMR layout check passed." -ForegroundColor Green
