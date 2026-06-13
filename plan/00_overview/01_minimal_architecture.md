# Minimal Architecture

```text
[0] Benchmark Manifest
        ↓
[1] Corpus Builder
        ↓
[2] Text Source Normalizer
        ↓
[3] Source Span Store
        ↓
[4] Claim + Evidence Store
        ↓
[5] Mechanism Claim Store
        ↓
[6] Mechanism Wiki View
        ↓
[7] Memory Query API
        ↓
[8] Idea Factory
        ↓
[9] Frozen Idea Bank
        ↓
[10] Future Idea Cluster Evaluator
```

## Text source normalizer

The normalizer accepts already-structured text sources and GROBID-derived TEI from born-digital PDFs.

```text
JATS/XML, TEI/XML, S2ORC JSON, TXT, MD, OpenAlex abstract
  -> section normalization

born-digital PDF with extractable text layer
  -> GROBID
  -> TEI/XML
  -> section normalization
```

Raw PDFs never enter LLM prompts. Visual PDF mining and OCR are not part of the MVP.

## Source of truth

```text
PostgreSQL tables = truth
MinIO artifacts = immutable raw text/XML/JSON/PDF artifacts and frozen exports
Markdown wiki = generated view
Langfuse = trace/cost view
```

No generated Markdown, graph export, TEI output, or report can override database records.
