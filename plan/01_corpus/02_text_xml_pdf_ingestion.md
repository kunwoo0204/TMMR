# Text/XML and Text-Layer PDF Ingestion Protocol

TMMR v1.5 ingests normalized text records. PDF is accepted only as a raw upstream artifact when deterministic text extraction succeeds.

## Accepted raw document types

```text
openalex_abstract
crossref_metadata
arxiv_metadata
arxiv_text
s2orc_json
jats_xml
tei_xml
plain_text
markdown
pdf_text_layer
```

## PDF handling

```text
pdf_text_layer
  -> GROBID
  -> TEI XML
  -> section normalization
  -> source spans
```

Rules:

```text
1. Raw PDF files are stored only as artifacts.
2. Raw PDFs are never sent to an LLM.
3. The LLM receives only bounded source spans extracted from normalized TEI/XML/JSON/text.
4. Scanned PDFs, OCR-only PDFs, figure mining, chart mining, and visual table extraction are skipped in MVP.
5. If PDF text extraction fails or section quality is below threshold, mark the document as unsupported_for_mvp.
```

## Section normalization

The normalizer extracts these section types:

```text
abstract
introduction
background
conclusion
summary
outlook
future_work
other
```

The first vertical slice uses:

```text
abstract
introduction
conclusion
summary
outlook
future_work
```

## Section record

```yaml
section_id:
paper_id:
work_family_id:
raw_document_id:
canonical_section_type:
original_heading:
heading_path:
text:
char_start:
char_end:
section_order:
source_document_type: jats_xml | tei_xml | s2orc_json | plain_text | markdown | openalex_abstract | grobid_tei_from_pdf
parser_name: text_xml_normalizer | grobid_then_text_xml_normalizer
parser_version:
normalizer_version:
confidence:
content_hash:
```

## Rule

No section text is silently rewritten. Cleaned text and raw extracted text are traceable through content hashes. For PDF-derived text, the GROBID TEI artifact is the auditable intermediate, not the raw PDF prompt.
