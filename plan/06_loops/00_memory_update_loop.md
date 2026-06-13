# Memory Update Loop

```text
raw source artifact
  -> text extraction for PDF sources
  -> section normalization
  -> source span generation
  -> claim extraction
  -> evidence classification
  -> mechanism claim construction
  -> validation
  -> wiki view update
  -> idea hook creation
```

## Text extraction branch

```text
JATS/XML, TEI/XML, S2ORC JSON, TXT, MD, OpenAlex abstract
  -> section normalization

born-digital PDF with text layer
  -> GROBID TEI
  -> section normalization

scanned or OCR-only PDF
  -> unsupported_for_mvp
```

## Stop conditions

Stop extraction for a span if:

```text
span is not cutoff-visible
span has already been extracted with same prompt/schema/model version
source artifact is raw PDF and no GROBID TEI exists
LLM output fails validation after configured retries
```
