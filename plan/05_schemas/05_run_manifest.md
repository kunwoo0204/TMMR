# Run Manifest

Every benchmark run writes a manifest.

```yaml
benchmark_id:
domain:
cutoff_year:
future_window:
visible_snapshot_id:
future_snapshot_id:
work_family_policy_version:
public_date_policy_version:
source_normalization_policy_version:
grobid_version:
retrieval_policy_version:
schema_version:
prompt_versions:
model_versions:
idea_bank_id:
manifest_hash:
frozen_at:
```

A manifest is immutable after publication.

## Source normalization policy

The manifest records whether PDF text extraction was enabled. When enabled, only GROBID-derived TEI from born-digital PDFs can become generation-visible source spans.
