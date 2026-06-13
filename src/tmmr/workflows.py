from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from hashlib import sha256
import json
from typing import Any

from tmmr.schemas import RunManifest

ActivityCallable = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class WorkflowContext:
    run_id: str
    domain: str
    cutoff_year: int
    cutoff_date: date
    corpus_snapshot_id: str
    future_snapshot_id: str = "future-snapshot"
    future_window: str = "2021:2021"


@dataclass(frozen=True)
class ActivitySpec:
    name: str
    payload: dict[str, Any]
    idempotency_key: str
    max_attempts: int = 2


@dataclass(frozen=True)
class WorkflowResult:
    workflow_name: str
    run_id: str
    outputs: dict[str, Any]
    manifest: RunManifest | None = None


@dataclass
class IdempotentActivityRunner:
    activities: dict[str, ActivityCallable]
    cache: dict[str, dict[str, Any]] = field(default_factory=dict)
    attempts: dict[str, int] = field(default_factory=dict)

    def run(self, spec: ActivitySpec) -> dict[str, Any]:
        if spec.idempotency_key in self.cache:
            return self.cache[spec.idempotency_key]
        last_error: Exception | None = None
        for _attempt in range(spec.max_attempts):
            self.attempts[spec.idempotency_key] = self.attempts.get(spec.idempotency_key, 0) + 1
            try:
                result = self.activities[spec.name](spec.payload)
            except Exception as exc:  # pragma: no cover - exercised by retry tests
                last_error = exc
                continue
            self.cache[spec.idempotency_key] = result
            return result
        if last_error is not None:
            raise last_error
        raise RuntimeError(f"activity {spec.name} did not run")


class BuildCorpusSnapshotWorkflow:
    workflow_name = "BuildCorpusSnapshotWorkflow"

    def run(self, context: WorkflowContext, runner: IdempotentActivityRunner) -> WorkflowResult:
        output = runner.run(
            _activity_spec(
                "build_corpus_snapshot",
                context,
                {"domain": context.domain, "cutoff_year": context.cutoff_year},
            )
        )
        return WorkflowResult(self.workflow_name, context.run_id, output)


class ExtractClaimsWorkflow:
    workflow_name = "ExtractClaimsWorkflow"

    def run(self, context: WorkflowContext, runner: IdempotentActivityRunner) -> WorkflowResult:
        output = runner.run(
            _activity_spec(
                "extract_claims",
                context,
                {"corpus_snapshot_id": context.corpus_snapshot_id},
            )
        )
        return WorkflowResult(self.workflow_name, context.run_id, output)


class BuildMemoryWorkflow:
    workflow_name = "BuildMemoryWorkflow"

    def run(self, context: WorkflowContext, runner: IdempotentActivityRunner) -> WorkflowResult:
        output = runner.run(
            _activity_spec(
                "build_memory",
                context,
                {"corpus_snapshot_id": context.corpus_snapshot_id},
            )
        )
        return WorkflowResult(self.workflow_name, context.run_id, output)


class GenerateIdeaBankWorkflow:
    workflow_name = "GenerateIdeaBankWorkflow"

    def run(self, context: WorkflowContext, runner: IdempotentActivityRunner) -> WorkflowResult:
        output = runner.run(
            _activity_spec(
                "generate_idea_bank",
                context,
                {"corpus_snapshot_id": context.corpus_snapshot_id},
            )
        )
        return WorkflowResult(self.workflow_name, context.run_id, output)


class EvaluateFutureMatchingWorkflow:
    workflow_name = "EvaluateFutureMatchingWorkflow"

    def run(self, context: WorkflowContext, runner: IdempotentActivityRunner) -> WorkflowResult:
        output = runner.run(
            _activity_spec(
                "evaluate_future_matching",
                context,
                {
                    "visible_snapshot_id": context.corpus_snapshot_id,
                    "future_snapshot_id": context.future_snapshot_id,
                    "future_window": context.future_window,
                },
            )
        )
        manifest = build_run_manifest(context, output)
        return WorkflowResult(self.workflow_name, context.run_id, output, manifest=manifest)


def build_run_manifest(context: WorkflowContext, output: dict[str, Any]) -> RunManifest:
    idea_bank_id = str(output.get("idea_bank_id", f"idea-bank-{context.run_id}"))
    manifest_payload = {
        "benchmark_id": context.run_id,
        "domain": context.domain,
        "cutoff_year": context.cutoff_year,
        "future_window": context.future_window,
        "visible_snapshot_id": context.corpus_snapshot_id,
        "future_snapshot_id": context.future_snapshot_id,
        "idea_bank_id": idea_bank_id,
        "metric_version": "metrics-v1",
    }
    manifest_hash = _stable_hash(manifest_payload)
    return RunManifest(
        benchmark_id=context.run_id,
        domain=context.domain,
        cutoff_year=context.cutoff_year,
        future_window=context.future_window,
        visible_snapshot_id=context.corpus_snapshot_id,
        future_snapshot_id=context.future_snapshot_id,
        work_family_policy_version="work-family-policy-v1",
        public_date_policy_version="public-date-policy-v1",
        source_normalization_policy_version="text-xml-normalizer-v1",
        grobid_version=None,
        retrieval_policy_version="retrieval-policy-v1",
        prompt_versions={"fake": "v1"},
        model_versions={"fake": "fake-mode"},
        idea_bank_id=idea_bank_id,
        manifest_hash=manifest_hash,
        frozen_at=datetime.now(UTC),
    )


def _activity_spec(name: str, context: WorkflowContext, payload: dict[str, Any]) -> ActivitySpec:
    full_payload = {
        "run_id": context.run_id,
        "cutoff_year": context.cutoff_year,
        "cutoff_date": context.cutoff_date.isoformat(),
        **payload,
    }
    return ActivitySpec(
        name=name,
        payload=full_payload,
        idempotency_key=_stable_hash({"name": name, "payload": full_payload}),
    )


def _stable_hash(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, default=str)
    return sha256(encoded.encode("utf-8")).hexdigest()
