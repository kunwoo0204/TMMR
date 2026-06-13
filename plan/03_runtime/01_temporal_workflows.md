# Temporal Workflows

## Workflows

```text
BuildCorpusSnapshotWorkflow
NormalizeTextSourcesWorkflow
ExtractMemoryWorkflow
GenerateIdeaBankWorkflow
EvaluateFutureIdeasWorkflow
```

## Activity rule

Temporal workflow code remains deterministic. External API calls, GROBID calls, LLM calls, database writes, vector search, and artifact writes run only inside activities.

## Task queues

```text
metadata_queue
text_normalization_queue
extraction_queue
memory_queue
idea_queue
evaluation_queue
```

## Idempotency

Every activity uses:

```text
run_id
task_id
input_hash
schema_version
prompt_version
model_version
extractor_version
```

Repeated execution with the same key must not create duplicate records.
