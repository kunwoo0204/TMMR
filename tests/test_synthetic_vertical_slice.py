from __future__ import annotations

import json
from pathlib import Path

from tmmr.synthetic import run_synthetic_vertical_slice


def test_synthetic_vertical_slice_writes_required_artifacts() -> None:
    output_dir = Path("artifacts/test_runs/synthetic_vertical_slice")

    artifacts = run_synthetic_vertical_slice(
        fixture_dir=Path("tests/fixtures/synthetic_psc"),
        cutoff_year=2020,
        future_window="2021:2021",
        output_dir=output_dir,
    )

    required = [
        "run_manifest.json",
        "source_spans.jsonl",
        "claims.jsonl",
        "mechanism_claims.jsonl",
        "idea_hooks.jsonl",
        "idea_cards.jsonl",
        "future_idea_objects.jsonl",
        "match_decisions.jsonl",
        "metrics.json",
    ]
    assert all((output_dir / name).exists() for name in required)
    assert artifacts.metrics == json.loads((output_dir / "metrics.json").read_text(encoding="utf-8"))
    assert _line_count(output_dir / "source_spans.jsonl") == 20
    assert _line_count(output_dir / "future_idea_objects.jsonl") == 5


def _line_count(path: Path) -> int:
    with path.open(encoding="utf-8") as handle:
        return sum(1 for _line in handle)
