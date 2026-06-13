# Public Date and Work Family Policy

## Visibility unit

The benchmark visibility unit is `work_family_id`, not `paper_id`.

A work family groups versions of the same scientific work:

```text
preprint
accepted manuscript
publisher online article
journal issue article
corrected version
structured full-text mirror
```

## First public date

```text
work_family.first_public_date = minimum trusted public date among all known family members
```

A family is visible at cutoff `t` only if:

```text
work_family.first_public_date <= YYYY-12-31
```

A family belongs to the future target only if:

```text
work_family.first_public_date > cutoff_date
and
work_family.first_public_date <= future_window_end
```

## Date confidence

Each date is stored with:

```text
source
date_type
date_value
confidence
raw_record_hash
harvested_at
usable_for_cutoff
```

Low-confidence date conflicts require audit before benchmark freeze.
