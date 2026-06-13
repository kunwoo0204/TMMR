# Source Span Store

A source span is the smallest evidence-bearing text unit used by extraction agents.

## SourceSpan

```yaml
span_id:
paper_id:
work_family_id:
section_id:
snapshot_id:
canonical_section_type:
text:
char_start:
char_end:
span_hash:
source_document_type:
source_path:
source_artifact_hash:
intermediate_artifact_path: nullable path to GROBID TEI when derived from PDF
intermediate_artifact_hash:
parser_name:
parser_version:
normalizer_version:
cutoff_visible:
created_at:
```

## Span rules

```text
1. A claim cannot exist without span_id.
2. A span cannot be used in generation unless cutoff_visible=true.
3. A span must keep its raw document hash and section hash.
4. A span from future-target snapshots cannot be returned by generation queries.
5. A PDF-derived span must point to the GROBID TEI intermediate artifact.
6. Raw PDF bytes are never an LLM input and never count as a source span.
```
