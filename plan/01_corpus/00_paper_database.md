# Paper Database

The paper database is a frozen, cutoff-aware scientific memory, not a live search interface.

## Approved source roles

| Source | Role |
|---|---|
| OpenAlex | broad metadata universe and abstracts |
| Crossref | DOI and publisher date validation |
| arXiv | preprint first-public-date validation |
| S2ORC | structured text and references when available |
| Local supplied XML/TXT/MD | full-text source when legally available |
| Born-digital PDF | raw artifact only; converted by GROBID to TEI/XML before LLM use |

Agents do not call external literature APIs. Only corpus-builder workflows do.

## Data flow

```text
external source snapshot
  -> raw source artifact
  -> normalized paper record
  -> work family linking
  -> cutoff snapshot membership
  -> text-source normalization
  -> section records
  -> source spans
```

## PDF rule

Readable PDFs are allowed only to produce normalized TEI/text. Raw PDF files, PDF pages, images, and figures are never exposed to LLM agents.
