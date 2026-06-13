# Implementation Summary

## Core data contract

```text
paper work family
  -> cutoff-visible paper record
  -> normalized section text
  -> source span
  -> atomic claim
  -> evidence record
  -> mechanism claim
  -> wiki page paragraph
  -> idea hook
  -> idea card
  -> future idea cluster match
```

PDFs are not LLM inputs. A readable PDF may enter only as a raw artifact that is converted to TEI/XML or normalized text before any LLM call.

## Minimal workflows

```text
BuildCorpusSnapshotWorkflow
NormalizeTextSourcesWorkflow
ExtractMemoryWorkflow
GenerateIdeaBankWorkflow
EvaluateFutureIdeasWorkflow
```

## Minimal agents

```text
TextSourceNormalizer
ClaimEvidenceExtractor
MechanismClaimBuilder
WikiCurator
ProblemCartographer
IdeaFactory
RedTeamReviewer
FutureIdeaExtractor
FutureMatcher
FeedbackPolicyUpdater
```

## Minimal acceptance test

A run is acceptable only if:

```text
1. every generated claim has a source_span_id;
2. every source span is cutoff-visible through work_family.first_public_date;
3. every source span comes from normalized text/XML/JSON or GROBID-derived TEI, not raw PDF bytes;
4. no LLM call receives a raw PDF or full paper by default;
5. every idea card cites supporting claim_ids;
6. the frozen idea bank is immutable during evaluation;
7. future papers are accessible only to evaluation workflows;
8. primary metrics are reported at future idea cluster level.
```
