from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path.cwd()

BANNED = [
    r"\bDocling\b",
    r"\bolmOCR\b",
    r"\bMarker\b",
    r"\bMinerU\b",
    r"\bNeo4j\b",
    r"\bDVC\b",
    r"\bPaperQA\b",
    r"\bGraphRAG\b",
    r"\bCrewAI\b",
    r"\bAutoGen\b",
    r"\bLlamaIndex\b",
    r"\bOCR\b",
    r"visual PDF retrieval",
    r"figure mining",
    r"chart mining",
    r"image table extraction",
]

# These files may discuss banned concepts as instructions or historical blueprint.
EXEMPT_DIRS = {
    ".git",
    ".venv",
    "plan",
    "artifacts",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}

EXEMPT_FILES = {
    "AGENTS.md",
    "PLAN.md",
    "ROADMAP.md",
    "TESTING.md",
    "STATUS.md",
    "CODEX_GOALS.md",
    "CODEX_POWERSHELL_GUIDE.md",
    "scripts/check_no_banned_patterns.py",
}

CHECK_EXTS = {".py", ".toml", ".yaml", ".yml", ".json", ".md", ".ps1"}

hits: list[tuple[str, int, str]] = []
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    rel = path.relative_to(ROOT).as_posix()
    if rel in EXEMPT_FILES:
        continue
    if any(part in EXEMPT_DIRS for part in path.relative_to(ROOT).parts):
        continue
    if path.suffix not in CHECK_EXTS:
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    for i, line in enumerate(text.splitlines(), start=1):
        for pattern in BANNED:
            if re.search(pattern, line, flags=re.IGNORECASE):
                hits.append((rel, i, line.strip()))
                break

if hits:
    print("Banned patterns found outside exempt files:")
    for rel, i, line in hits[:200]:
        print(f"{rel}:{i}: {line}")
    if len(hits) > 200:
        print(f"... {len(hits) - 200} more")
    sys.exit(1)

print("No banned patterns found outside exempt files.")
