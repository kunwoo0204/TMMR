from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
import re
from typing import Literal, cast

from tmmr.schemas import PaperRecord, SourcePublicDate, SourceSpan, WorkFamily, WorkFamilyMember

PUBLIC_DATE_TYPES = {
    "published",
    "published_online",
    "published_print",
    "accepted",
    "posted",
    "preprint_posted",
    "version_posted",
    "first_public",
}

NON_PUBLIC_DATE_TYPES = {
    "deposited",
    "indexed",
    "updated",
    "created",
    "harvested",
}


@dataclass(frozen=True)
class PublicDateResolution:
    work_family_id: str
    first_public_date: date | None
    confidence: float
    audit_status: str
    audit_reasons: tuple[str, ...]
    used_date_ids: tuple[str, ...]


@dataclass(frozen=True)
class VisibilityDecision:
    work_family_id: str
    cutoff_visible: bool
    first_public_date: date | None
    reason: str

    def proof(self) -> dict[str, str | bool | None]:
        return {
            "work_family_id": self.work_family_id,
            "cutoff_visible": self.cutoff_visible,
            "first_public_date": self.first_public_date.isoformat()
            if self.first_public_date
            else None,
            "reason": self.reason,
        }


class SourcePublicDateResolver:
    def resolve(self, work_family_id: str, dates: Iterable[SourcePublicDate]) -> PublicDateResolution:
        usable_dates = [date_record for date_record in dates if _is_cutoff_usable(date_record)]
        if not usable_dates:
            return PublicDateResolution(
                work_family_id=work_family_id,
                first_public_date=None,
                confidence=0.0,
                audit_status="audit_required",
                audit_reasons=("no usable public date",),
                used_date_ids=(),
            )

        audit_reasons = _date_conflict_reasons(usable_dates)
        first_public = min(date_record.date_value for date_record in usable_dates)
        confidence = min(date_record.confidence for date_record in usable_dates)
        return PublicDateResolution(
            work_family_id=work_family_id,
            first_public_date=first_public,
            confidence=confidence,
            audit_status="audit_required" if audit_reasons else "ok",
            audit_reasons=tuple(audit_reasons),
            used_date_ids=tuple(date_record.date_id for date_record in usable_dates),
        )


class WorkFamilyResolver:
    def resolve(
        self,
        papers: Iterable[PaperRecord],
        public_dates: Iterable[SourcePublicDate],
    ) -> tuple[list[WorkFamily], list[WorkFamilyMember]]:
        papers_by_family: dict[str, list[PaperRecord]] = defaultdict(list)
        for paper in papers:
            papers_by_family[paper.work_family_id or _family_id_for_title(paper.title)].append(paper)

        dates_by_family: dict[str, list[SourcePublicDate]] = defaultdict(list)
        for public_date in public_dates:
            dates_by_family[public_date.work_family_id].append(public_date)

        resolver = SourcePublicDateResolver()
        families: list[WorkFamily] = []
        members: list[WorkFamilyMember] = []
        for work_family_id, family_papers in sorted(papers_by_family.items()):
            resolution = resolver.resolve(work_family_id, dates_by_family.get(work_family_id, []))
            canonical_title = sorted(family_papers, key=lambda paper: paper.title)[0].title
            families.append(
                WorkFamily(
                    work_family_id=work_family_id,
                    canonical_title=canonical_title,
                    first_public_date=resolution.first_public_date,
                    first_public_date_confidence=resolution.confidence,
                    audit_status=cast(
                        Literal["ok", "audit_required", "blocked"],
                        resolution.audit_status,
                    ),
                )
            )
            for paper in family_papers:
                members.append(
                    WorkFamilyMember(
                        work_family_id=work_family_id,
                        paper_id=paper.paper_id,
                        version_type="known_version",
                        merge_confidence=0.9,
                        merge_reason="declared work_family_id",
                    )
                )
        return families, members


class CutoffVisibilityService:
    def is_visible(self, family: WorkFamily, cutoff_date: date) -> VisibilityDecision:
        if family.first_public_date is None:
            return VisibilityDecision(
                work_family_id=family.work_family_id,
                cutoff_visible=False,
                first_public_date=None,
                reason="missing first_public_date",
            )
        if family.audit_status != "ok":
            return VisibilityDecision(
                work_family_id=family.work_family_id,
                cutoff_visible=False,
                first_public_date=family.first_public_date,
                reason=f"audit status {family.audit_status}",
            )
        visible = family.first_public_date <= cutoff_date
        return VisibilityDecision(
            work_family_id=family.work_family_id,
            cutoff_visible=visible,
            first_public_date=family.first_public_date,
            reason="first_public_date <= cutoff_date"
            if visible
            else "first_public_date after cutoff_date",
        )

    def is_future_target(
        self,
        family: WorkFamily,
        *,
        cutoff_date: date,
        future_window_end: date,
    ) -> VisibilityDecision:
        if family.first_public_date is None:
            return VisibilityDecision(
                work_family_id=family.work_family_id,
                cutoff_visible=False,
                first_public_date=None,
                reason="missing first_public_date",
            )
        if family.audit_status != "ok":
            return VisibilityDecision(
                work_family_id=family.work_family_id,
                cutoff_visible=False,
                first_public_date=family.first_public_date,
                reason=f"audit status {family.audit_status}",
            )
        in_future = cutoff_date < family.first_public_date <= future_window_end
        return VisibilityDecision(
            work_family_id=family.work_family_id,
            cutoff_visible=in_future,
            first_public_date=family.first_public_date,
            reason="first_public_date inside future window"
            if in_future
            else "first_public_date outside future window",
        )

    def apply_to_spans(
        self,
        spans: Iterable[SourceSpan],
        families: dict[str, WorkFamily],
        cutoff_date: date,
    ) -> list[SourceSpan]:
        updated: list[SourceSpan] = []
        for span in spans:
            family = families.get(span.work_family_id)
            visible = family is not None and self.is_visible(family, cutoff_date).cutoff_visible
            updated.append(span.model_copy(update={"cutoff_visible": visible}))
        return updated


def _is_cutoff_usable(public_date: SourcePublicDate) -> bool:
    date_type = public_date.date_type.strip().lower()
    if date_type in NON_PUBLIC_DATE_TYPES:
        return False
    if date_type not in PUBLIC_DATE_TYPES:
        return False
    return public_date.usable_for_cutoff


def _date_conflict_reasons(public_dates: list[SourcePublicDate]) -> list[str]:
    by_paper: dict[str, list[SourcePublicDate]] = defaultdict(list)
    for public_date in public_dates:
        by_paper[public_date.paper_id].append(public_date)

    reasons: list[str] = []
    for paper_id, dates in by_paper.items():
        values = [item.date_value for item in dates]
        if (max(values) - min(values)).days > 30:
            reasons.append(f"conflicting public dates for {paper_id}")
    return reasons


def _family_id_for_title(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"wf-{slug[:80]}"
