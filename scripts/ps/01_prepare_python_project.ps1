$ErrorActionPreference = "Stop"
Set-Location "C:\TMMR"

if (!(Get-Command python -ErrorAction SilentlyContinue)) {
  Write-Host "Python was not found. Install Python 3.11+ first, then rerun." -ForegroundColor Red
  exit 1
}

if (!(Test-Path "pyproject.toml")) {
@'
[project]
name = "tmmr"
version = "0.1.0"
description = "Time-Machine Materials Research Agent Harness"
requires-python = ">=3.11"
dependencies = []

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.mypy]
python_version = "3.11"
strict = true
'@ | Set-Content -Encoding UTF8 pyproject.toml
}

if (!(Test-Path "src\tmmr")) { New-Item -ItemType Directory -Force "src\tmmr" | Out-Null }
if (!(Test-Path "tests")) { New-Item -ItemType Directory -Force "tests" | Out-Null }
if (!(Test-Path "artifacts\runs")) { New-Item -ItemType Directory -Force "artifacts\runs" | Out-Null }

if (!(Test-Path ".env.example")) {
@'
TMMR_ENV=local
TMMR_FAKE_LLM=1
TMMR_FAKE_LANGFUSE=1
TMMR_SKIP_GROBID_INTEGRATION=1
DATABASE_URL=postgresql+psycopg://tmmr:tmmr@localhost:5432/tmmr
MINIO_ENDPOINT=http://localhost:9000
GROBID_URL=http://localhost:8070
'@ | Set-Content -Encoding UTF8 .env.example
}

Write-Host "Python project bootstrap check completed." -ForegroundColor Green
