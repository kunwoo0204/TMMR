# Agent List

TMMR v1.5 uses a small set of implementation agents.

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

These are roles inside workflows, not autonomous services.

PDF text extraction is not an agent role. It is a corpus ingestion activity that converts readable PDFs into TEI/XML before any LLM step.
