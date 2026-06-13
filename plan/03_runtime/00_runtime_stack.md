# Runtime Stack

## Components

| Component | Responsibility |
|---|---|
| Temporal | durable workflow, retries, schedules, task queues |
| LangGraph | inner agent reasoning graph and checkpoint state |
| Pydantic v2 | all object contracts |
| Instructor | structured LLM extraction and retry |
| Langfuse | traces, prompt versions, token and cost tracking |
| PostgreSQL | source of truth |
| pgvector | vector retrieval over spans, claims, ideas |
| MinIO | raw text/XML/JSON/PDF artifacts and frozen exports |
| GROBID | PDF-to-TEI text extraction for born-digital PDFs only |

## Runtime boundary

GROBID is a deterministic text-extraction service, not an LLM reader. Its only MVP role is:

```text
born-digital PDF with text layer
  -> TEI/XML
  -> section normalization
```

## Removed from runtime

The minimal implementation does not include separate graph databases, OCR pipelines, visual document parsers, layout-mining tools, table-image extraction, or coding agents as runtime components.
