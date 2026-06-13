from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from hashlib import sha256
from typing import TypeVar

from pydantic import Field

from tmmr.schemas import TmmrModel

T = TypeVar("T")


class TraceContext(TmmrModel):
    run_id: str = Field(min_length=1)
    workflow_id: str = Field(min_length=1)
    activity_id: str = Field(min_length=1)
    agent_role: str = Field(min_length=1)
    cutoff_year: int = Field(ge=1800)
    corpus_snapshot_id: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    schema_version: str = Field(min_length=1)
    input_hash: str = Field(min_length=1)


class ModelCallRecord(TmmrModel):
    run_id: str
    workflow_id: str
    activity_id: str
    agent_role: str
    cutoff_year: int
    corpus_snapshot_id: str
    prompt_version: str
    model_name: str
    schema_version: str
    input_hash: str
    output_hash: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cost_usd: float = Field(ge=0)
    validation_retries: int = Field(ge=0)
    created_at: datetime

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class FakeLangfuseClient:
    def __init__(self) -> None:
        self.records: list[ModelCallRecord] = []

    def log_model_call(self, record: ModelCallRecord) -> None:
        self.records.append(record)


class CostLedger:
    def __init__(self) -> None:
        self._records: list[ModelCallRecord] = []

    def add(self, record: ModelCallRecord) -> None:
        self._records.append(record)

    @property
    def total_tokens(self) -> int:
        return sum(record.total_tokens for record in self._records)

    @property
    def total_cost_usd(self) -> float:
        return sum(record.cost_usd for record in self._records)


class ModelCallLogger:
    def __init__(
        self,
        *,
        langfuse_client: FakeLangfuseClient | None = None,
        cost_ledger: CostLedger | None = None,
    ) -> None:
        self._client = langfuse_client or FakeLangfuseClient()
        self._ledger = cost_ledger or CostLedger()

    @property
    def fake_client(self) -> FakeLangfuseClient:
        return self._client

    @property
    def cost_ledger(self) -> CostLedger:
        return self._ledger

    def record_model_call(
        self,
        *,
        context: TraceContext,
        output_text: str,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float,
        validation_retries: int,
    ) -> ModelCallRecord:
        record = ModelCallRecord(
            run_id=context.run_id,
            workflow_id=context.workflow_id,
            activity_id=context.activity_id,
            agent_role=context.agent_role,
            cutoff_year=context.cutoff_year,
            corpus_snapshot_id=context.corpus_snapshot_id,
            prompt_version=context.prompt_version,
            model_name=context.model_name,
            schema_version=context.schema_version,
            input_hash=context.input_hash,
            output_hash=_hash_text(output_text),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            validation_retries=validation_retries,
            created_at=datetime.now(UTC),
        )
        self._client.log_model_call(record)
        self._ledger.add(record)
        return record

    def call_with_logging(
        self,
        *,
        context: TraceContext,
        call: Callable[[], T],
        output_to_text: Callable[[T], str] = str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        cost_usd: float = 0.0,
        validation_retries: int = 0,
    ) -> T:
        output = call()
        self.record_model_call(
            context=context,
            output_text=output_to_text(output),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            validation_retries=validation_retries,
        )
        return output


def _hash_text(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()
