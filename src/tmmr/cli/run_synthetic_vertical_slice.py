from __future__ import annotations

import argparse
from pathlib import Path

from tmmr.synthetic import run_synthetic_vertical_slice as _run_synthetic_vertical_slice


def run_synthetic_vertical_slice(
    *,
    fixture_dir: Path,
    cutoff_year: int,
    future_window: str,
    output_dir: Path,
) -> dict[str, float]:
    artifacts = _run_synthetic_vertical_slice(
        fixture_dir=fixture_dir,
        cutoff_year=cutoff_year,
        future_window=future_window,
        output_dir=output_dir,
    )
    return artifacts.metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the TMMR synthetic vertical slice.")
    parser.add_argument("--fixture-dir", required=True, type=Path)
    parser.add_argument("--cutoff-year", required=True, type=int)
    parser.add_argument("--future-window", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    artifacts = _run_synthetic_vertical_slice(
        fixture_dir=args.fixture_dir,
        cutoff_year=args.cutoff_year,
        future_window=args.future_window,
        output_dir=args.output_dir,
    )
    print(
        "Synthetic vertical slice complete: "
        f"{len(artifacts.source_spans)} spans, "
        f"{len(artifacts.idea_cards)} idea cards, "
        f"{len(artifacts.match_decisions)} matches"
    )


if __name__ == "__main__":
    main()
