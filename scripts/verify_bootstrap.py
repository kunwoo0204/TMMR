from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path.cwd()

required = [
    "AGENTS.md",
    "PLAN.md",
    "ROADMAP.md",
    "TESTING.md",
    "STATUS.md",
    "pyproject.toml",
    "src/tmmr",
    "tests",
    "plan/README.md",
    "plan/IMPLEMENTATION_SUMMARY.md",
    "plan/00_overview",
    "plan/01_corpus",
    "plan/02_memory",
    "plan/03_runtime",
    "plan/04_agents",
    "plan/05_schemas",
    "plan/06_loops",
    "plan/07_evaluation",
    "plan/08_mvp",
    "plan/09_appendix",
]

missing = [p for p in required if not (ROOT / p).exists()]
if missing:
    print("TMMR bootstrap check failed. Missing paths:")
    for p in missing:
        print(f"- {p}")
    sys.exit(1)

print("TMMR bootstrap check passed.")
