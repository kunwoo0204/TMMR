# Codex CLI `/goal` commands for TMMR

Use these only inside Codex CLI running from `C:\TMMR`.

## Preflight

```text
/plan Read AGENTS.md, PLAN.md, ROADMAP.md, TESTING.md, STATUS.md, and the plan/ directory. Verify that the repository is ready for a /goal run. Check whether any required files are missing. Do not implement yet. Produce a concise setup report and the exact goal text you recommend using next.
```

## Goal 1: M0-M5

```text
/goal Complete TMMR foundation milestones M0 through M5 from ROADMAP.md, verified by TESTING.md fast checks, type checks, database roundtrip tests, ingestion fixture tests, cutoff policy tests, RetrievalGateway leakage tests, and scripts/check_no_banned_patterns.py. Preserve every invariant in AGENTS.md. Work milestone by milestone, add tests before or with implementation, run relevant tests after each change, fix failures before moving on, and update STATUS.md after each checkpoint. Do not add unapproved frameworks. Do not pass raw PDFs to LLMs. PDF support is limited to text-layer PDF -> GROBID -> TEI/XML -> source spans. Stop with a blocker report in STATUS.md if any required dependency, credential, or architectural decision is missing after two focused repair attempts.
```

## Goal 2: M6-M8

```text
/goal Complete TMMR extraction, memory, and idea generation milestones M6 through M8 from ROADMAP.md, verified by fake-LLM tests and a synthetic run that creates valid AtomicClaim, EvidenceRecord, MechanismClaim, IdeaHook, and IdeaCard objects from cutoff-visible source spans. Preserve AGENTS.md invariants: every claim must have source_span_id, EvidenceNode must not be MechanismNode, all retrieval must go through RetrievalGateway, and generation code must not access future corpus data. Use Instructor wrappers only behind fake-mode-compatible interfaces. Run tests after each increment, fix failures before continuing, update STATUS.md with evidence and blockers, and run scripts/check_no_banned_patterns.py before declaring completion.
```

## Goal 3: M9-M12

```text
/goal Complete TMMR evaluation, workflow, observability, and synthetic end-to-end milestones M9 through M12 from ROADMAP.md, verified by future idea matching tests, decomposed M0-M5 judge tests, novelty-filtered cluster coverage metrics, Temporal workflow orchestration tests with mocks, Langfuse fake-client logging tests, scripts/check_no_banned_patterns.py, and the synthetic vertical slice command in TESTING.md. Preserve AGENTS.md invariants, especially future corpus isolation and frozen idea bank immutability. Run tests after every checkpoint, fix failures before moving on, update STATUS.md, and stop only when the synthetic end-to-end run passes or a blocker report explains exactly what is missing.
```

## Review command after each goal

```text
/review Review the current repository against AGENTS.md, ROADMAP.md, and TESTING.md. Focus on architecture violations, missing tests, future corpus leakage, raw PDF-to-LLM paths, missing source_span_id, EvidenceNode/MechanismNode confusion, RetrievalGateway bypasses, and unapproved dependencies. Produce a concise review with required fixes.
```
