# TMMR Agent Development Rules

This repository implements the Time-Machine Materials Research Agent Harness.

Codex must treat `plan/` as the implementation blueprint. The current expected layout is:

```text
C:\TMMR\
  plan\
    README.md
    IMPLEMENTATION_SUMMARY.md
    00_overview\
    01_corpus\
    02_memory\
    03_runtime\
    04_agents\
    05_schemas\
    06_loops\
    07_evaluation\
    08_mvp\
    09_appendix\
```

## Non-negotiable invariants

1. Do not pass raw PDFs to LLMs.
2. Readable PDFs are allowed only as upstream artifacts for deterministic text extraction.
3. PDF path must be: text-layer PDF -> GROBID -> TEI/XML -> normalized source spans -> LLM extraction.
4. Do not implement OCR, scanned PDF handling, figure mining, chart mining, image table extraction, or visual PDF retrieval.
5. LLMs receive only cutoff-visible source spans, not full papers by default.
6. Every AtomicClaim must have source_span_id.
7. Every EvidenceRecord must have source_span_id.
8. EvidenceNode is not MechanismNode.
9. MechanismClaim source_node and target_node must not be EvidenceNode.
10. cutoff visibility is based on work_family.first_public_date, not paper.public_date alone.
11. Generation code must never access future corpus tables.
12. All literature retrieval must go through RetrievalGateway.
13. Agent code must not receive raw database sessions.
14. PostgreSQL is the source of truth.
15. Markdown wiki output is a generated view only.
16. Temporal is for durable workflow orchestration.
17. LangGraph is for inner agent reasoning graphs.
18. Pydantic v2 models define all contracts.
19. Instructor is used for structured LLM extraction.
20. Langfuse logs model calls, prompt versions, model version, token/cost, and run metadata.
21. Do not add unrequested frameworks.

## Approved runtime stack

Allowed:

- Python 3.11+
- Pydantic v2
- SQLAlchemy 2.x
- Alembic
- PostgreSQL + pgvector
- MinIO
- Temporal
- LangGraph
- Instructor
- Langfuse
- GROBID
- Typer/Rich for CLI utilities
- pytest, ruff, mypy for development

Do not add:

- Docling
- olmOCR
- OCR frameworks
- Neo4j
- DVC
- PaperQA
- GraphRAG frameworks
- CrewAI
- AutoGen
- LlamaIndex
- LangChain chains outside LangGraph needs
- new agent frameworks

Small utility dependencies are allowed only when they are directly needed for XML/JSON/date parsing, hashing, testing, or CLI ergonomics.

## Codex operating rules under /goal

1. Read this file first.
2. Read PLAN.md, ROADMAP.md, TESTING.md, STATUS.md, and `plan/README.md`.
3. Inspect the specific blueprint files relevant to the current milestone.
4. Pick the next incomplete milestone from ROADMAP.md.
5. Implement the smallest useful increment.
6. Add or update tests with the implementation.
7. Run the relevant PowerShell test command from TESTING.md.
8. Fix failures before moving on.
9. Update STATUS.md after every checkpoint with:
   - milestone
   - files changed
   - tests run
   - pass/fail status
   - blockers
   - next action
10. Do not mark the goal complete unless the acceptance criteria pass.

## Stop conditions

Stop and write a blocker report in STATUS.md if:

1. Required credentials are missing.
2. Docker services cannot start after two focused repair attempts.
3. A dependency conflict cannot be resolved without changing the approved stack.
4. Tests require paid external APIs and no fake mode exists.
5. Implementing the next step would violate AGENTS.md.
6. The `plan/` directory is missing or does not contain the expected blueprint files.
