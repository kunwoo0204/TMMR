# Extraction Agents

## TextSourceNormalizer

Input: OpenAlex abstract, S2ORC JSON, JATS/XML, TEI/XML, TXT/MD, or GROBID-derived TEI from a readable PDF.  
Output: canonical sections and source spans.

This agent never receives raw PDF bytes. PDF-to-TEI conversion is completed before this agent runs.

## ClaimEvidenceExtractor

Input: bounded source spans.  
Output: AtomicClaim and EvidenceRecord objects.

## MechanismClaimBuilder

Input: claims, evidence records, ontology terms.  
Output: MechanismClaim objects.

## Validation rules

```text
claim.span_id required
evidence.span_id required
mechanism_claim.source_claim_ids required
Evidence cannot be a source or target Mechanism node
cutoff_visible required for generation memory
raw_pdf_input forbidden for all LLM extraction calls
full_paper_input forbidden unless explicitly approved by a run policy and document is below token threshold
```
