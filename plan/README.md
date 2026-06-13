# TMMR Harness Minimal Text/XML + Text-Layer PDF Implementation Blueprint v1.5

This package is the implementation-minimal version of the Time-Machine Materials Research Agent Harness.

It keeps only the parts required to build the first working system:

```text
cutoff-safe normalized text corpus
  -> source spans
  -> atomic claims and evidence records
  -> materials mechanism claims
  -> mechanism wiki pages
  -> idea cards
  -> frozen idea bank
  -> future idea cluster matching
```

## Hard scope

TMMR v1.5 handles papers as normalized text records, not as visual documents.

Accepted upstream sources:

```text
OpenAlex metadata and abstracts
Crossref DOI/date metadata
arXiv metadata and text/source-derived text when available
S2ORC structured JSON when available
publisher or local JATS/XML/TEI/XML/TXT/MD supplied to the corpus builder
born-digital PDF with extractable text layer, converted to TEI/XML by GROBID before LLM use
```

PDF policy:

```text
PDF is allowed only as an upstream raw artifact for deterministic text extraction.
The LLM never receives a raw PDF file.
The LLM never receives a full paper by default.
The LLM receives only cutoff-visible source spans from normalized text/XML/JSON.
Scanned PDFs, OCR-only PDFs, visual layout reasoning, figure mining, chart mining, and image/table visual extraction are out of MVP scope.
```

## Runtime stack

```text
Temporal          durable long-running workflows
LangGraph         inner agent reasoning graphs
Pydantic v2       canonical object contracts
Instructor        structured extraction/retry for LLM calls
Langfuse          traces, prompts, token and cost tracking
PostgreSQL        source of truth
pgvector          vector search over spans, claims, ideas
MinIO             raw text/XML/JSON/PDF artifacts and frozen exports
GROBID            PDF-to-TEI text extractor for born-digital PDFs only
```

## What is source of truth

PostgreSQL is the source of truth. Markdown wiki pages, reports, graph exports, and JSONL files are generated views.

## Primary implementation target

The first vertical slice is:

```text
perovskite solar cells
cutoff 2020
future window 2021
abstract/introduction/conclusion/outlook source spans
text/XML/S2ORC/JATS/TEI first, GROBID-derived TEI from readable PDFs when no structured full text is available
```
