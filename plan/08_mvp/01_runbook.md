# MVP Runbook

## Step 1. Build corpus

```text
create domain seed query
harvest OpenAlex metadata
validate DOI/date with Crossref
link arXiv versions when present
link work families
freeze visible and future snapshots
```

## Step 2. Normalize text sources

```text
store raw text/XML/JSON/PDF artifacts
convert readable PDFs to TEI/XML with GROBID when no structured full text is available
skip scanned/OCR-only PDFs for MVP
normalize sections
create source spans
validate cutoff visibility
```

## Step 3. Extract memory

```text
extract atomic claims from bounded source spans
classify evidence
build mechanism claims
update wiki views
create idea hooks
```

## Step 4. Generate idea bank

```text
retrieve problem subgraphs
run IdeaFactoryGraph
red-team and validate idea cards
freeze idea bank
```

## Step 5. Evaluate

```text
extract future idea objects
cluster future ideas
match frozen ideas to clusters
compute metrics
run leakage audits
publish benchmark manifest
```
