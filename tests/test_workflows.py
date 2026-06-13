from __future__ import annotations

from datetime import date

import pytest

from tmmr.workflows import (
    BuildCorpusSnapshotWorkflow,
    BuildMemoryWorkflow,
    EvaluateFutureMatchingWorkflow,
    ExtractClaimsWorkflow,
    GenerateIdeaBankWorkflow,
    IdempotentActivityRunner,
    WorkflowContext,
)


def _context() -> WorkflowContext:
    return WorkflowContext(
        run_id="run1",
        domain="perovskite solar cells",
        cutoff_year=2020,
        cutoff_date=date(2020, 12, 31),
        corpus_snapshot_id="snap-2020",
        future_snapshot_id="snap-2021",
    )


def test_workflows_call_mocked_activities_and_manifest_is_produced() -> None:
    activities = {
        "build_corpus_snapshot": lambda payload: {"snapshot_id": "snap-2020", **payload},
        "extract_claims": lambda payload: {"claims": ["c1"], **payload},
        "build_memory": lambda payload: {"idea_hooks": ["h1"], **payload},
        "generate_idea_bank": lambda payload: {"idea_bank_id": "bank1", **payload},
        "evaluate_future_matching": lambda payload: {
            "idea_bank_id": "bank1",
            "metrics": {"cluster_coverage_M3": 1.0},
            **payload,
        },
    }
    runner = IdempotentActivityRunner(activities)
    context = _context()

    assert BuildCorpusSnapshotWorkflow().run(context, runner).outputs["snapshot_id"] == "snap-2020"
    assert ExtractClaimsWorkflow().run(context, runner).outputs["claims"] == ["c1"]
    assert BuildMemoryWorkflow().run(context, runner).outputs["idea_hooks"] == ["h1"]
    assert GenerateIdeaBankWorkflow().run(context, runner).outputs["idea_bank_id"] == "bank1"
    result = EvaluateFutureMatchingWorkflow().run(context, runner)

    assert result.manifest is not None
    assert result.manifest.benchmark_id == "run1"
    assert result.manifest.idea_bank_id == "bank1"


def test_activity_runner_retries_then_caches_successful_result() -> None:
    calls = {"count": 0}

    def flaky_activity(payload: dict[str, object]) -> dict[str, object]:
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("temporary activity failure")
        return {"ok": True, **payload}

    runner = IdempotentActivityRunner({"build_corpus_snapshot": flaky_activity})
    context = _context()
    workflow = BuildCorpusSnapshotWorkflow()

    first = workflow.run(context, runner)
    second = workflow.run(context, runner)

    assert first.outputs == second.outputs
    assert calls["count"] == 2


def test_activity_runner_raises_after_retries() -> None:
    def failing_activity(_payload: dict[str, object]) -> dict[str, object]:
        raise RuntimeError("still failing")

    runner = IdempotentActivityRunner({"build_corpus_snapshot": failing_activity})

    with pytest.raises(RuntimeError, match="still failing"):
        BuildCorpusSnapshotWorkflow().run(_context(), runner)
