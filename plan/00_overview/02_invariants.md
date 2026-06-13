# Invariants

1. Generation workflows cannot access future-target records.
2. Cutoff visibility is decided by `work_family.first_public_date`, not by a single paper record.
3. Every claim must have a source span.
4. Every source span must come from an approved normalized text/XML/JSON record or GROBID-derived TEI from a readable PDF.
5. Raw PDFs are never passed to LLM calls.
6. Whole papers are not passed to LLM calls by default; extraction uses bounded source spans.
7. Scanned PDFs, OCR-only PDFs, figure mining, chart mining, image mining, and visual layout reasoning are outside MVP scope.
8. Evidence records are not mechanism nodes.
9. Mechanism claims must store condition, location, time stage, scale, and confidence when available.
10. Idea cards must cite supporting claims.
11. Frozen idea banks are immutable.
12. Future matching results can update only the next run policy, not the already frozen idea bank.
13. All LLM outputs must pass Pydantic validation before storage.
