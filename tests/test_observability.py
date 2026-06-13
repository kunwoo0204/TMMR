from __future__ import annotations

from tmmr.observability import CostLedger, FakeLangfuseClient, ModelCallLogger, TraceContext


def _context() -> TraceContext:
    return TraceContext(
        run_id="run1",
        workflow_id="workflow1",
        activity_id="activity1",
        agent_role="extractor",
        cutoff_year=2020,
        corpus_snapshot_id="snap-2020",
        prompt_version="prompt-v1",
        model_name="fake-model",
        schema_version="v1",
        input_hash="input-hash",
    )


def test_fake_langfuse_logger_records_required_model_call_fields() -> None:
    client = FakeLangfuseClient()
    ledger = CostLedger()
    logger = ModelCallLogger(langfuse_client=client, cost_ledger=ledger)

    record = logger.record_model_call(
        context=_context(),
        output_text="structured output",
        input_tokens=10,
        output_tokens=5,
        cost_usd=0.01,
        validation_retries=2,
    )

    assert client.records == [record]
    assert record.run_id == "run1"
    assert record.agent_role == "extractor"
    assert record.prompt_version == "prompt-v1"
    assert record.model_name == "fake-model"
    assert record.schema_version == "v1"
    assert record.corpus_snapshot_id == "snap-2020"
    assert record.cutoff_year == 2020
    assert record.total_tokens == 15
    assert record.cost_usd == 0.01
    assert record.validation_retries == 2
    assert ledger.total_tokens == 15
    assert ledger.total_cost_usd == 0.01


def test_call_with_logging_uses_fake_client_by_default() -> None:
    logger = ModelCallLogger()

    result = logger.call_with_logging(
        context=_context(),
        call=lambda: {"ok": True},
        output_to_text=str,
        input_tokens=3,
        output_tokens=4,
        cost_usd=0.02,
        validation_retries=0,
    )

    assert result == {"ok": True}
    assert logger.fake_client.records[0].total_tokens == 7
    assert logger.cost_ledger.total_cost_usd == 0.02
