from __future__ import annotations

from pathlib import Path

import tmmr


def test_package_exports_version() -> None:
    assert tmmr.__version__ == "0.1.0"


def test_required_bootstrap_paths_exist() -> None:
    root = Path(__file__).resolve().parents[1]

    for relative_path in [
        "pyproject.toml",
        "src/tmmr",
        "tests",
        "scripts/run_checks.ps1",
        "scripts/check_no_banned_patterns.py",
        "scripts/verify_bootstrap.py",
    ]:
        assert (root / relative_path).exists()
