# TMMR Implementation Roadmap

Codex must complete milestones in order. Do not skip a milestone unless STATUS.md records the blocker and the reason.

## M0. Repository bootstrap

Acceptance:

- pyproject.toml exists
- src/tmmr package exists
- tests directory exists
- ruff, pytest, mypy can run
- no external services required

## M1. Core Pydantic schemas

Implement:

- WorkFamily
- WorkFamilyMember
- PaperRecord
- SourcePublicDate
- CorpusSnapshot
- SourceSpan
- AtomicClaim
- EvidenceRecord
- EvidenceLink
- MechanismClaim
- IdeaHook
- IdeaCard
- FutureIdeaObject
- FutureIdeaCluster
- MatchDecision
- RunManifest
- AgentRunEnvelope
- RetrievalRequest
- RetrievalResult

Acceptance:

- validation tests pass
- AtomicClaim requires source_span_id
- EvidenceRecord requires source_span_id
- MechanismClaim rejects EvidenceNode as source or target
- RetrievalRequest requires cutoff_year, cutoff_date, corpus_snapshot_id, requester_agent_role, and run_id

## M2. Database schema

Implement:

- SQLAlchemy models
- Alembic migration
- repositories for core objects

Acceptance:

- alembic upgrade head works when DATABASE_URL is available
- roundtrip tests pass for WorkFamily -> PaperRecord -> SourceSpan -> AtomicClaim

## M3. Text/XML/PDF-text-layer ingestion

Implement:

- TXT/MD loader
- JATS/XML loader
- TEI/XML loader
- S2ORC-like JSON loader
- GROBID TEI loader
- optional GROBID client for text-layer PDF -> TEI/XML
- section normalizer
- source span builder

Acceptance:

- fixture TXT/XML/TEI/JSON produce source spans
- raw PDF is never an LLM input
- no OCR or visual mining code exists

## M4. Work-family and cutoff policy

Implement:

- SourcePublicDateResolver
- WorkFamilyResolver
- CutoffVisibilityService

Acceptance:

- preprint in 2020 and journal in 2021 is visible for 2020
- no-preprint 2021 article is not visible for 2020
- Crossref deposited date is not used as public date
- conflicting dates create audit_required status

## M5. RetrievalGateway

Implement:

- query_source_spans
- query_atomic_claims
- query_mechanism_claims
- query_idea_hooks
- get_context_capsule
- retrieval_logs

Acceptance:

- generation role cannot access future corpus
- evaluator can access future corpus only in evaluation mode
- missing cutoff metadata fails closed
- all results include visibility proof

## M6. Claim/evidence/mechanism extraction

Implement:

- fake extractor for tests
- Instructor-backed extraction wrapper behind fake-mode-compatible interface
- ClaimExtractionAgent
- EvidenceExtractionAgent
- MechanismClaimDraftAgent

Acceptance:

- fake mode tests pass without external API calls
- extracted claims always include source_span_id
- A/I/C claims are not promoted to direct evidence without method/result support
- EvidenceNode is not MechanismNode

## M7. Memory update and idea hooks

Implement:

- ClaimMergeService
- MechanismClaimStore
- IdeaHookGenerator
- MarkdownWikiViewGenerator

Acceptance:

- duplicate claims can be merged
- conflicts are preserved, not overwritten
- wiki view includes claim_id and source_span_id
- idea hooks link to source claims and mechanism claims

## M8. Minimal idea generation

Implement LangGraph graph:

- ProblemCartographerNode
- IdeaHookSelectionNode
- TradeoffSplitterNode
- FunctionalEquivalentNode
- LocationTransferNode
- IdeaDeveloperNode
- RedTeamNode
- IdeaCardValidationNode

Acceptance:

- fake mode generates valid IdeaCards from synthetic idea hooks
- all retrieval goes through RetrievalGateway
- idea cards include evidence_basis, controls, risks, generation_operators

## M9. Future idea matching

Implement:

- FutureIdeaExtractor
- FutureIdeaClusterer
- CandidatePairRetriever
- M0M5Judge
- NoveltyFilter
- MetricsCalculator

Acceptance:

- synthetic generated ideas and future ideas produce match table
- primary metrics are computed:
  - cluster_coverage_M3
  - cluster_coverage_M4
  - novel_cluster_coverage_M3
  - novel_cluster_coverage_M4

## M10. Temporal workflows

Implement:

- BuildCorpusSnapshotWorkflow
- ExtractClaimsWorkflow
- BuildMemoryWorkflow
- GenerateIdeaBankWorkflow
- EvaluateFutureMatchingWorkflow

Acceptance:

- workflow code is deterministic
- external IO is inside activities
- run manifest is produced
- retry/idempotency tests pass with mocks

## M11. Langfuse observability

Implement:

- TraceContext
- Langfuse wrapper
- model call logging
- cost ledger

Acceptance:

- fake Langfuse tests pass
- every model-call wrapper logs run_id, agent_role, prompt_version, model_name, schema_version, corpus_snapshot_id, cutoff_year, tokens, cost, validation retries

## M12. End-to-end vertical slice

Implement synthetic fixture run.

Input:

- 20 cutoff-visible paper records
- 5 future paper records

Pipeline:

```text
source spans -> claims -> mechanism claims -> idea hooks -> idea cards -> future idea objects -> matching -> metrics
```

Acceptance:

- one PowerShell command runs the full synthetic pipeline
- all tests pass
- output artifacts are written to artifacts/runs/<run_id>
- STATUS.md says complete
