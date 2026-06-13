from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any, cast
from urllib import request
from xml.etree import ElementTree

from tmmr.schemas import (
    CanonicalSectionType,
    PaperSection,
    SourceDocumentType,
    SourceSpan,
)

NORMALIZER_VERSION = "text-xml-normalizer-v1"
PARSER_VERSION = "v1"
SUPPORTED_SECTION_TYPES: set[CanonicalSectionType] = {
    "abstract",
    "introduction",
    "background",
    "conclusion",
    "summary",
    "outlook",
    "future_work",
}


class UnsupportedDocumentError(ValueError):
    pass


@dataclass(frozen=True)
class NormalizedDocument:
    source_path: str
    source_document_type: SourceDocumentType
    source_artifact_hash: str
    sections: list[PaperSection]
    spans: list[SourceSpan]


class GrobidClient:
    def __init__(self, grobid_url: str) -> None:
        self._grobid_url = grobid_url.rstrip("/")

    def convert_pdf_to_tei(self, pdf_path: Path, timeout_seconds: int = 60) -> str:
        boundary = f"----tmmr-{sha256(str(datetime.now(UTC)).encode()).hexdigest()[:16]}"
        data = pdf_path.read_bytes()
        body = b"\r\n".join(
            [
                f"--{boundary}".encode(),
                (
                    'Content-Disposition: form-data; name="input"; '
                    f'filename="{pdf_path.name}"'
                ).encode(),
                b"Content-Type: application/pdf",
                b"",
                data,
                f"--{boundary}--".encode(),
                b"",
            ]
        )
        endpoint = f"{self._grobid_url}/api/processFulltextDocument"
        http_request = request.Request(
            endpoint,
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with request.urlopen(http_request, timeout=timeout_seconds) as response:
            response_bytes = cast(bytes, response.read())
            return response_bytes.decode("utf-8")


def load_source_document(
    path: Path,
    *,
    document_type: SourceDocumentType,
    paper_id: str,
    work_family_id: str,
    snapshot_id: str,
    cutoff_visible: bool,
    raw_document_id: str | None = None,
    extraction_artifact_id: str | None = None,
    intermediate_artifact_path: str | None = None,
    intermediate_artifact_hash: str | None = None,
    span_max_chars: int = 1200,
) -> NormalizedDocument:
    if document_type == "pdf_text_layer":
        msg = "pdf_text_layer must be converted to GROBID TEI before source span creation"
        raise UnsupportedDocumentError(msg)
    if document_type == "grobid_tei_from_pdf" and not (
        extraction_artifact_id and intermediate_artifact_path
    ):
        msg = "GROBID-derived TEI requires extraction_artifact_id and intermediate path"
        raise UnsupportedDocumentError(msg)

    text = path.read_text(encoding="utf-8")
    source_hash = hash_text(text)
    raw_id = raw_document_id or stable_id("raw", str(path), source_hash)
    sections = normalize_sections(
        text,
        document_type=document_type,
        paper_id=paper_id,
        work_family_id=work_family_id,
        raw_document_id=raw_id,
        extraction_artifact_id=extraction_artifact_id,
    )
    spans = build_source_spans(
        sections,
        snapshot_id=snapshot_id,
        cutoff_visible=cutoff_visible,
        source_path=str(path),
        source_artifact_hash=source_hash,
        intermediate_artifact_path=intermediate_artifact_path,
        intermediate_artifact_hash=intermediate_artifact_hash,
        extraction_artifact_id=extraction_artifact_id,
        span_max_chars=span_max_chars,
    )
    return NormalizedDocument(
        source_path=str(path),
        source_document_type=document_type,
        source_artifact_hash=source_hash,
        sections=sections,
        spans=spans,
    )


def normalize_sections(
    text: str,
    *,
    document_type: SourceDocumentType,
    paper_id: str,
    work_family_id: str,
    raw_document_id: str,
    extraction_artifact_id: str | None = None,
) -> list[PaperSection]:
    section_specs: list[tuple[CanonicalSectionType, str, str]]
    if document_type in {"plain_text", "openalex_abstract", "arxiv_text"}:
        section_specs = [("abstract", "Abstract", clean_text(text))]
    elif document_type == "markdown":
        section_specs = _sections_from_markdown(text)
    elif document_type in {"jats_xml", "tei_xml", "grobid_tei_from_pdf"}:
        section_specs = _sections_from_xml(text, document_type)
    elif document_type == "s2orc_json":
        section_specs = _sections_from_s2orc_json(text)
    else:
        msg = f"Unsupported normalized document type: {document_type}"
        raise UnsupportedDocumentError(msg)

    sections: list[PaperSection] = []
    cursor = 0
    for order, (canonical, heading, section_text) in enumerate(section_specs):
        if not section_text:
            continue
        start = text.find(section_text, cursor)
        if start < 0:
            start = cursor
        end = start + len(section_text)
        cursor = end
        section_type = canonical
        section_id = stable_id(
            "section",
            paper_id,
            work_family_id,
            raw_document_id,
            str(order),
            section_text,
        )
        sections.append(
            PaperSection(
                section_id=section_id,
                paper_id=paper_id,
                work_family_id=work_family_id,
                raw_document_id=raw_document_id,
                extraction_artifact_id=extraction_artifact_id,
                canonical_section_type=section_type,
                original_heading=heading,
                heading_path=[heading] if heading else [],
                text=section_text,
                char_start=start,
                char_end=end,
                section_order=order,
                source_document_type=document_type,
                parser_name=_parser_name(document_type),
                parser_version=PARSER_VERSION,
                normalizer_version=NORMALIZER_VERSION,
                confidence=1.0 if section_type in SUPPORTED_SECTION_TYPES else 0.7,
                content_hash=hash_text(section_text),
            )
        )
    return sections


def build_source_spans(
    sections: list[PaperSection],
    *,
    snapshot_id: str,
    cutoff_visible: bool,
    source_path: str,
    source_artifact_hash: str,
    intermediate_artifact_path: str | None = None,
    intermediate_artifact_hash: str | None = None,
    extraction_artifact_id: str | None = None,
    span_max_chars: int = 1200,
) -> list[SourceSpan]:
    spans: list[SourceSpan] = []
    for section in sections:
        if section.source_document_type == "pdf_text_layer":
            msg = "pdf_text_layer cannot be used to build source spans"
            raise UnsupportedDocumentError(msg)
        for chunk_index, (offset, chunk) in enumerate(_chunk_text(section.text, span_max_chars)):
            span_id = stable_id(
                "span",
                section.paper_id,
                section.section_id,
                str(chunk_index),
                chunk,
            )
            spans.append(
                SourceSpan(
                    source_span_id=span_id,
                    paper_id=section.paper_id,
                    work_family_id=section.work_family_id,
                    section_id=section.section_id,
                    snapshot_id=snapshot_id,
                    canonical_section_type=section.canonical_section_type,
                    text=chunk,
                    char_start=section.char_start + offset,
                    char_end=section.char_start + offset + len(chunk),
                    span_hash=hash_text(chunk),
                    source_document_type=section.source_document_type,
                    source_path=source_path,
                    source_artifact_hash=source_artifact_hash,
                    intermediate_artifact_path=intermediate_artifact_path,
                    intermediate_artifact_hash=intermediate_artifact_hash,
                    extraction_artifact_id=extraction_artifact_id,
                    parser_name=section.parser_name,
                    parser_version=section.parser_version,
                    normalizer_version=section.normalizer_version,
                    cutoff_visible=cutoff_visible,
                )
            )
    return spans


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def hash_text(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()


def stable_id(prefix: str, *parts: str) -> str:
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"


def canonical_section_type(heading: str) -> CanonicalSectionType:
    normalized = heading.lower().replace("_", " ").replace("-", " ")
    if "abstract" in normalized:
        return "abstract"
    if "intro" in normalized:
        return "introduction"
    if "background" in normalized:
        return "background"
    if "conclusion" in normalized:
        return "conclusion"
    if "summary" in normalized:
        return "summary"
    if "outlook" in normalized:
        return "outlook"
    if "future" in normalized:
        return "future_work"
    return "other"


def _parser_name(document_type: SourceDocumentType) -> str:
    if document_type == "grobid_tei_from_pdf":
        return "grobid_then_text_xml_normalizer"
    return "text_xml_normalizer"


def _sections_from_markdown(text: str) -> list[tuple[CanonicalSectionType, str, str]]:
    sections: list[tuple[CanonicalSectionType, str, str]] = []
    current_heading = "Abstract"
    current_lines: list[str] = []
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            _append_section(sections, current_heading, current_lines)
            current_heading = line.lstrip("#").strip() or "other"
            current_lines = []
        else:
            current_lines.append(line)
    _append_section(sections, current_heading, current_lines)
    return sections


def _append_section(
    sections: list[tuple[CanonicalSectionType, str, str]],
    heading: str,
    lines: list[str],
) -> None:
    section_text = clean_text("\n".join(lines))
    if section_text:
        sections.append((canonical_section_type(heading), heading, section_text))


def _sections_from_xml(
    text: str,
    document_type: SourceDocumentType,
) -> list[tuple[CanonicalSectionType, str, str]]:
    root = ElementTree.fromstring(text)
    sections: list[tuple[CanonicalSectionType, str, str]] = []
    abstract = _first_element(root, "abstract")
    if abstract is not None:
        sections.append(("abstract", "Abstract", clean_text(_text_content(abstract))))

    section_names = {"sec"} if document_type == "jats_xml" else {"div"}
    for element in root.iter():
        if _local_name(element.tag) not in section_names:
            continue
        heading = _first_child_text(element, {"title", "head"}) or "Other"
        section_text = clean_text(_text_content_without_heading(element, heading))
        if section_text:
            sections.append((canonical_section_type(heading), heading, section_text))
    if not sections:
        sections.append(("other", "Other", clean_text(_text_content(root))))
    return sections


def _sections_from_s2orc_json(text: str) -> list[tuple[CanonicalSectionType, str, str]]:
    data = cast(dict[str, Any], json.loads(text))
    sections: list[tuple[CanonicalSectionType, str, str]] = []
    abstract = data.get("abstract")
    if isinstance(abstract, str) and abstract.strip():
        sections.append(("abstract", "Abstract", clean_text(abstract)))

    body = data.get("body_text")
    if isinstance(body, list):
        for item in body:
            if not isinstance(item, dict):
                continue
            heading_value = item.get("section") or item.get("section_name") or "Other"
            text_value = item.get("text")
            if isinstance(heading_value, str) and isinstance(text_value, str):
                sections.append(
                    (
                        canonical_section_type(heading_value),
                        heading_value,
                        clean_text(text_value),
                    )
                )

    section_map = data.get("sections")
    if isinstance(section_map, dict):
        for heading_value, text_value in section_map.items():
            if isinstance(heading_value, str) and isinstance(text_value, str):
                sections.append(
                    (
                        canonical_section_type(heading_value),
                        heading_value,
                        clean_text(text_value),
                    )
                )
    return sections


def _chunk_text(text: str, span_max_chars: int) -> list[tuple[int, str]]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[tuple[int, str]] = []
    buffer: list[str] = []
    buffer_start = 0
    cursor = 0
    for sentence in sentences:
        if not sentence:
            continue
        sentence_start = text.find(sentence, cursor)
        if sentence_start < 0:
            sentence_start = cursor
        candidate = clean_text(" ".join([*buffer, sentence]))
        if buffer and len(candidate) > span_max_chars:
            chunks.append((buffer_start, clean_text(" ".join(buffer))))
            buffer = [sentence]
            buffer_start = sentence_start
        elif len(sentence) > span_max_chars:
            chunks.extend(_hard_chunks(sentence_start, sentence, span_max_chars))
            buffer = []
            buffer_start = sentence_start + len(sentence)
        else:
            if not buffer:
                buffer_start = sentence_start
            buffer.append(sentence)
        cursor = sentence_start + len(sentence)
    if buffer:
        chunks.append((buffer_start, clean_text(" ".join(buffer))))
    return chunks


def _hard_chunks(start: int, text: str, span_max_chars: int) -> list[tuple[int, str]]:
    chunks: list[tuple[int, str]] = []
    for offset in range(0, len(text), span_max_chars):
        chunk = text[offset : offset + span_max_chars].strip()
        if chunk:
            chunks.append((start + offset, chunk))
    return chunks


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _text_content(element: ElementTree.Element[str]) -> str:
    return " ".join(part.strip() for part in element.itertext() if part.strip())


def _first_element(
    root: ElementTree.Element[str],
    local_name: str,
) -> ElementTree.Element[str] | None:
    for element in root.iter():
        if _local_name(element.tag) == local_name:
            return element
    return None


def _first_child_text(element: ElementTree.Element[str], names: set[str]) -> str | None:
    for child in list(element):
        if _local_name(child.tag) in names:
            return clean_text(_text_content(child))
    return None


def _text_content_without_heading(element: ElementTree.Element[str], heading: str) -> str:
    text = _text_content(element)
    if heading and text.startswith(heading):
        text = text[len(heading) :]
    return text
