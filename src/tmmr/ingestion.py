from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import cast
from urllib import request as urllib_request
from xml.etree import ElementTree

from tmmr.schemas import CanonicalSectionType, PaperSection, SourceDocumentType, SourceSpan

NORMALIZER_VERSION = "v1"
PARSER_VERSION = "v1"
GENERATION_SECTION_TYPES: set[CanonicalSectionType] = {
    "abstract",
    "introduction",
    "conclusion",
    "summary",
    "outlook",
    "future_work",
}


@dataclass(frozen=True)
class SourceDocument:
    raw_document_id: str
    paper_id: str
    work_family_id: str
    document_type: SourceDocumentType
    text: str
    source_path: str | None = None
    extraction_artifact_id: str | None = None
    intermediate_artifact_path: str | None = None
    intermediate_artifact_hash: str | None = None

    @property
    def content_hash(self) -> str:
        return stable_hash(self.text)


def stable_hash(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def load_text_document(
    path: Path,
    *,
    raw_document_id: str,
    paper_id: str,
    work_family_id: str,
    document_type: SourceDocumentType | None = None,
) -> SourceDocument:
    inferred_type = document_type or _document_type_from_suffix(path)
    return SourceDocument(
        raw_document_id=raw_document_id,
        paper_id=paper_id,
        work_family_id=work_family_id,
        document_type=inferred_type,
        text=path.read_text(encoding="utf-8"),
        source_path=str(path),
    )


def load_s2orc_json_document(
    path: Path,
    *,
    raw_document_id: str,
    paper_id: str,
    work_family_id: str,
) -> SourceDocument:
    return SourceDocument(
        raw_document_id=raw_document_id,
        paper_id=paper_id,
        work_family_id=work_family_id,
        document_type="s2orc_json",
        text=path.read_text(encoding="utf-8"),
        source_path=str(path),
    )


class GrobidClient:
    def __init__(self, grobid_url: str, *, timeout_seconds: int = 30) -> None:
        self._grobid_url = grobid_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    def pdf_text_layer_to_tei(self, pdf_path: Path) -> str:
        if pdf_path.suffix.lower() != ".pdf":
            raise ValueError("GROBID input must be a PDF artifact")
        endpoint = f"{self._grobid_url}/api/processFulltextDocument"
        boundary = "----tmmr-grobid-boundary"
        pdf_bytes = pdf_path.read_bytes()
        body = (
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; name="input"; filename="source.pdf"\r\n'
            "Content-Type: application/pdf\r\n\r\n"
        ).encode("utf-8") + pdf_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
        req = urllib_request.Request(
            endpoint,
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with urllib_request.urlopen(req, timeout=self._timeout_seconds) as response:
            response_bytes = cast(bytes, response.read())
            return response_bytes.decode("utf-8")


class TextSourceNormalizer:
    def normalize(self, document: SourceDocument) -> list[PaperSection]:
        if document.document_type == "pdf_text_layer":
            raise ValueError("PDF text-layer artifacts must be converted to GROBID TEI first")

        extracted = _extract_sections(document.document_type, document.text)
        sections: list[PaperSection] = []
        cursor = 0
        for index, (heading, section_type, text) in enumerate(extracted):
            clean_text = _clean_text(text)
            if not clean_text:
                continue
            start = document.text.find(text, cursor)
            if start < 0:
                start = cursor
            end = start + len(text)
            cursor = end
            section_id = f"{document.raw_document_id}:section:{index}"
            sections.append(
                PaperSection(
                    section_id=section_id,
                    paper_id=document.paper_id,
                    work_family_id=document.work_family_id,
                    raw_document_id=document.raw_document_id,
                    extraction_artifact_id=document.extraction_artifact_id,
                    canonical_section_type=section_type,
                    original_heading=heading,
                    heading_path=[heading] if heading else [],
                    text=clean_text,
                    char_start=start,
                    char_end=end,
                    section_order=index,
                    source_document_type=document.document_type,
                    parser_name=_parser_name(document.document_type),
                    parser_version=PARSER_VERSION,
                    normalizer_version=NORMALIZER_VERSION,
                    confidence=0.9,
                    content_hash=stable_hash(clean_text),
                )
            )
        return sections


class SourceSpanBuilder:
    def __init__(self, *, max_chars: int = 900) -> None:
        self._max_chars = max_chars

    def build_spans(
        self,
        *,
        sections: list[PaperSection],
        snapshot_id: str,
        cutoff_visible: bool,
        source_path: str | None = None,
        source_artifact_hash: str | None = None,
        intermediate_artifact_path: str | None = None,
        intermediate_artifact_hash: str | None = None,
    ) -> list[SourceSpan]:
        spans: list[SourceSpan] = []
        for section in sections:
            if section.canonical_section_type not in GENERATION_SECTION_TYPES:
                continue
            for chunk_index, (offset, text) in enumerate(_chunk_text(section.text, self._max_chars)):
                span_id = f"{section.section_id}:span:{chunk_index}"
                char_start = section.char_start + offset
                char_end = char_start + len(text)
                spans.append(
                    SourceSpan(
                        source_span_id=span_id,
                        paper_id=section.paper_id,
                        work_family_id=section.work_family_id,
                        section_id=section.section_id,
                        snapshot_id=snapshot_id,
                        canonical_section_type=section.canonical_section_type,
                        text=text,
                        char_start=char_start,
                        char_end=char_end,
                        span_hash=stable_hash(text),
                        source_document_type=section.source_document_type,
                        source_path=source_path,
                        source_artifact_hash=source_artifact_hash,
                        intermediate_artifact_path=intermediate_artifact_path,
                        intermediate_artifact_hash=intermediate_artifact_hash,
                        extraction_artifact_id=section.extraction_artifact_id,
                        parser_name=section.parser_name,
                        parser_version=section.parser_version,
                        normalizer_version=section.normalizer_version,
                        cutoff_visible=cutoff_visible,
                    )
                )
        return spans


def _document_type_from_suffix(path: Path) -> SourceDocumentType:
    suffix = path.suffix.lower()
    if suffix == ".md":
        return "markdown"
    if suffix == ".txt":
        return "plain_text"
    if suffix == ".json":
        return "s2orc_json"
    if suffix == ".xml":
        text = path.read_text(encoding="utf-8", errors="ignore")[:300].lower()
        return "tei_xml" if "tei" in text else "jats_xml"
    raise ValueError(f"Unsupported source suffix: {suffix}")


def _parser_name(document_type: SourceDocumentType) -> str:
    if document_type == "grobid_tei_from_pdf":
        return "grobid_then_text_xml_normalizer"
    return "text_xml_normalizer"


def _extract_sections(
    document_type: SourceDocumentType, text: str
) -> list[tuple[str | None, CanonicalSectionType, str]]:
    if document_type in {"plain_text", "markdown", "openalex_abstract", "arxiv_text"}:
        return _extract_heading_sections(text)
    if document_type in {"tei_xml", "grobid_tei_from_pdf"}:
        return _extract_tei_sections(text)
    if document_type == "jats_xml":
        return _extract_jats_sections(text)
    if document_type == "s2orc_json":
        return _extract_s2orc_sections(text)
    if document_type in {"crossref_metadata", "arxiv_metadata"}:
        return []
    raise ValueError(f"Unsupported normalized document type: {document_type}")


def _extract_heading_sections(text: str) -> list[tuple[str | None, CanonicalSectionType, str]]:
    blocks = re.split(r"(?m)^(?:#{1,6}\s*)?([A-Za-z][A-Za-z _-]{2,60})\s*:\s*$", text)
    if len(blocks) >= 3:
        sections: list[tuple[str | None, CanonicalSectionType, str]] = []
        lead = blocks[0].strip()
        if lead:
            sections.append(("Abstract", "abstract", lead))
        for heading, body in zip(blocks[1::2], blocks[2::2], strict=False):
            sections.append((heading.strip(), canonical_section_type(heading), body))
        return sections
    return [("Abstract", "abstract", text)]


def _extract_jats_sections(text: str) -> list[tuple[str | None, CanonicalSectionType, str]]:
    root = ElementTree.fromstring(text)
    sections: list[tuple[str | None, CanonicalSectionType, str]] = []
    abstract_text = _joined_text(root.findall(".//{*}abstract"))
    if abstract_text:
        sections.append(("Abstract", "abstract", abstract_text))
    for sec in root.findall(".//{*}sec"):
        heading = _joined_text(sec.findall("./{*}title")) or "Other"
        paragraphs = _joined_text(sec.findall("./{*}p"))
        if paragraphs:
            sections.append((heading, canonical_section_type(heading), paragraphs))
    if not sections:
        sections.append(("Abstract", "abstract", _all_text(root)))
    return sections


def _extract_tei_sections(text: str) -> list[tuple[str | None, CanonicalSectionType, str]]:
    root = ElementTree.fromstring(text)
    sections: list[tuple[str | None, CanonicalSectionType, str]] = []
    abstract_nodes = root.findall(".//{*}abstract")
    abstract_text = _joined_text(abstract_nodes)
    if abstract_text:
        sections.append(("Abstract", "abstract", abstract_text))
    for div in root.findall(".//{*}div"):
        heading = _joined_text(div.findall("./{*}head")) or "Other"
        paragraphs = _joined_text(div.findall("./{*}p"))
        if paragraphs:
            sections.append((heading, canonical_section_type(heading), paragraphs))
    if not sections:
        sections.append(("Abstract", "abstract", _all_text(root)))
    return sections


def _extract_s2orc_sections(text: str) -> list[tuple[str | None, CanonicalSectionType, str]]:
    record = json.loads(text)
    if not isinstance(record, dict):
        raise ValueError("S2ORC-like JSON must be an object")
    sections: list[tuple[str | None, CanonicalSectionType, str]] = []
    abstract = _s2orc_text(record.get("abstract"))
    if abstract:
        sections.append(("Abstract", "abstract", abstract))
    body = record.get("body_text", [])
    if isinstance(body, list):
        for item in body:
            if not isinstance(item, dict):
                continue
            heading = str(item.get("section") or item.get("heading") or "Other")
            body_text = _s2orc_text(item.get("text"))
            if body_text:
                sections.append((heading, canonical_section_type(heading), body_text))
    return sections


def _s2orc_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        chunks: list[str] = []
        for item in value:
            if isinstance(item, str):
                chunks.append(item)
            elif isinstance(item, dict) and isinstance(item.get("text"), str):
                chunks.append(str(item["text"]))
        return "\n".join(chunks)
    return ""


def canonical_section_type(heading: str | None) -> CanonicalSectionType:
    normalized = (heading or "").strip().lower()
    if "abstract" in normalized:
        return "abstract"
    if "intro" in normalized:
        return "introduction"
    if "background" in normalized:
        return "background"
    if "concl" in normalized:
        return "conclusion"
    if "summary" in normalized:
        return "summary"
    if "outlook" in normalized:
        return "outlook"
    if "future" in normalized:
        return "future_work"
    return "other"


def _joined_text(elements: list[ElementTree.Element]) -> str:
    return "\n".join(_all_text(element) for element in elements if _all_text(element))


def _all_text(element: ElementTree.Element) -> str:
    return _clean_text(" ".join(part.strip() for part in element.itertext() if part.strip()))


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _chunk_text(text: str, max_chars: int) -> list[tuple[int, str]]:
    clean_text = _clean_text(text)
    if len(clean_text) <= max_chars:
        return [(0, clean_text)]
    chunks: list[tuple[int, str]] = []
    start = 0
    while start < len(clean_text):
        end = min(start + max_chars, len(clean_text))
        if end < len(clean_text):
            split_at = clean_text.rfind(" ", start, end)
            if split_at > start:
                end = split_at
        chunk = clean_text[start:end].strip()
        if chunk:
            chunks.append((start, chunk))
        start = end + 1
    return chunks
