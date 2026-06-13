from __future__ import annotations

from datetime import date

from tmmr.policy import CutoffVisibilityService, SourcePublicDateResolver, WorkFamilyResolver
from tmmr.schemas import PaperRecord, SourcePublicDate


def _public_date(
    *,
    date_id: str,
    paper_id: str,
    work_family_id: str,
    date_type: str,
    date_value: date,
    source: str = "publisher",
    usable_for_cutoff: bool = True,
) -> SourcePublicDate:
    return SourcePublicDate(
        date_id=date_id,
        paper_id=paper_id,
        work_family_id=work_family_id,
        source=source,
        date_type=date_type,
        date_value=date_value,
        confidence=0.9,
        raw_record_hash=f"hash-{date_id}",
        usable_for_cutoff=usable_for_cutoff,
    )


def test_preprint_2020_journal_2021_family_visible_for_2020() -> None:
    papers = [
        PaperRecord(
            paper_id="preprint",
            work_family_id="wf1",
            title="Buried interface passivation",
            public_date=date(2020, 8, 1),
        ),
        PaperRecord(
            paper_id="journal",
            work_family_id="wf1",
            title="Buried interface passivation",
            public_date=date(2021, 3, 1),
        ),
    ]
    public_dates = [
        _public_date(
            date_id="d-preprint",
            paper_id="preprint",
            work_family_id="wf1",
            date_type="preprint_posted",
            date_value=date(2020, 8, 1),
            source="arxiv",
        ),
        _public_date(
            date_id="d-journal",
            paper_id="journal",
            work_family_id="wf1",
            date_type="published_online",
            date_value=date(2021, 3, 1),
        ),
    ]

    families, _members = WorkFamilyResolver().resolve(papers, public_dates)
    decision = CutoffVisibilityService().is_visible(families[0], date(2020, 12, 31))

    assert families[0].first_public_date == date(2020, 8, 1)
    assert decision.cutoff_visible is True


def test_no_preprint_2021_article_not_visible_for_2020() -> None:
    resolution = SourcePublicDateResolver().resolve(
        "wf2",
        [
            _public_date(
                date_id="d1",
                paper_id="journal-only",
                work_family_id="wf2",
                date_type="published_online",
                date_value=date(2021, 1, 15),
            )
        ],
    )

    decision = CutoffVisibilityService().is_visible(
        family=resolution_to_family("wf2", resolution.first_public_date, resolution.audit_status),
        cutoff_date=date(2020, 12, 31),
    )

    assert decision.cutoff_visible is False
    assert decision.reason == "first_public_date after cutoff_date"


def test_crossref_deposited_date_is_not_cutoff_public_date() -> None:
    resolution = SourcePublicDateResolver().resolve(
        "wf3",
        [
            _public_date(
                date_id="d-deposited",
                paper_id="p1",
                work_family_id="wf3",
                date_type="deposited",
                date_value=date(2020, 1, 1),
                source="crossref",
            )
        ],
    )

    assert resolution.first_public_date is None
    assert resolution.audit_status == "audit_required"


def test_conflicting_public_dates_require_audit() -> None:
    resolution = SourcePublicDateResolver().resolve(
        "wf4",
        [
            _public_date(
                date_id="d-openalex",
                paper_id="p1",
                work_family_id="wf4",
                date_type="published_online",
                date_value=date(2020, 1, 1),
                source="openalex",
            ),
            _public_date(
                date_id="d-publisher",
                paper_id="p1",
                work_family_id="wf4",
                date_type="published_online",
                date_value=date(2020, 5, 15),
                source="publisher",
            ),
        ],
    )

    assert resolution.audit_status == "audit_required"
    assert "conflicting public dates for p1" in resolution.audit_reasons


def resolution_to_family(work_family_id: str, first_public_date: date | None, audit_status: str):
    from tmmr.schemas import WorkFamily

    return WorkFamily(
        work_family_id=work_family_id,
        canonical_title="Synthetic family",
        first_public_date=first_public_date,
        audit_status=audit_status,
    )
