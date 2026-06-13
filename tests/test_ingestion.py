from __future__ import annotations

import json
from pathlib import Path

import pytest

from tmmr.ingestion import UnsupportedDocumentError, load_source_document
from tmmr.schemas import SourceDocumentType

FIXTURE_ROOT = Path("artifacts/test_ingestion")


def write_text_fixture(name: str, body: str) -> Path:
    FIXTURE_ROOT.mkdir(parents=True, exist_ok=True)
    path = FIXTURE_ROOT / name
    path.write_text(body, encoding="utf-8")
    return path


def test_plain_text_source_produces_source_span() -> None:
    path = write_text_fixture(
        "paper.txt",
        "Interface passivation suppresses trap-mediated recombination in perovskites.",
    )

    document = load_source_document(
        path,
        document_type="plain_text",
        paper_id="p1",
        work_family_id="wf1",
        snapshot_id="snap-2020",
        cutoff_visible=True,
    )

    assert document.sections[0].canonical_section_type == "abstract"
    assert document.spans[0].source_span_id
    assert document.spans[0].source_document_type == "plain_text"
    assert document.spans[0].cutoff_visible is True


def test_markdown_sections_are_normalized() -> None:
    path = write_text_fixture(
        "paper.md",
        "# Abstract\nPassivation improves stability.\n"
        "# Introduction\nInterfaces are a major loss pathway.\n"
        "# Outlook\nFuture work should isolate buried-interface chemistry.",
    )

    document = load_source_document(
        path,
        document_type="markdown",
        paper_id="p1",
        work_family_id="wf1",
        snapshot_id="snap-2020",
        cutoff_visible=True,
    )

    assert [section.canonical_section_type for section in document.sections] == [
        "abstract",
        "introduction",
        "outlook",
    ]
    assert len(document.spans) == 3


@pytest.mark.parametrize(
    ("document_type", "body"),
    [
        (
            "jats_xml",
            """
            <article>
              <front><article-meta><abstract><p>Perovskite devices lose voltage.</p></abstract></article-meta></front>
              <body><sec><title>Conclusion</title><p>Passivation reduced interfacial defects.</p></sec></body>
            </article>
            """,
        ),
        (
            "tei_xml",
            """
            <TEI>
              <text>
                <front><abstract><p>Perovskite interfaces are unstable.</p></abstract></front>
                <body><div><head>Introduction</head><p>Interface chemistry controls recombination.</p></div></body>
              </text>
            </TEI>
            """,
        ),
    ],
)
def test_xml_sources_produce_spans(
    document_type: SourceDocumentType,
    body: str,
) -> None:
    path = write_text_fixture(f"paper-{document_type}.xml", body)

    document = load_source_document(
        path,
        document_type=document_type,
        paper_id="p1",
        work_family_id="wf1",
        snapshot_id="snap-2020",
        cutoff_visible=True,
    )

    assert document.sections
    assert document.spans
    assert all(span.source_document_type == document_type for span in document.spans)


def test_s2orc_like_json_source_produces_spans() -> None:
    path = write_text_fixture(
        "paper.json",
        json.dumps(
            {
                "abstract": "Additives suppress ion migration.",
                "body_text": [
                    {
                        "section": "Future Work",
                        "text": "Buried-interface additives should be tested under heat stress.",
                    }
                ],
            }
        ),
    )

    document = load_source_document(
        path,
        document_type="s2orc_json",
        paper_id="p1",
        work_family_id="wf1",
        snapshot_id="snap-2020",
        cutoff_visible=True,
    )

    assert [section.canonical_section_type for section in document.sections] == [
        "abstract",
        "future_work",
    ]
    assert len(document.spans) == 2


def test_grobid_tei_source_requires_artifact_reference() -> None:
    path = write_text_fixture(
        "paper.tei.xml",
        """
        <TEI><text><front><abstract><p>Text extracted through GROBID.</p></abstract></front></text></TEI>
        """,
    )

    with pytest.raises(UnsupportedDocumentError):
        load_source_document(
            path,
            document_type="grobid_tei_from_pdf",
            paper_id="p1",
            work_family_id="wf1",
            snapshot_id="snap-2020",
            cutoff_visible=True,
        )

    document = load_source_document(
        path,
        document_type="grobid_tei_from_pdf",
        paper_id="p1",
        work_family_id="wf1",
        snapshot_id="snap-2020",
        cutoff_visible=True,
        extraction_artifact_id="grobid-artifact-1",
        intermediate_artifact_path=str(path),
        intermediate_artifact_hash="tei-hash",
    )

    assert document.spans[0].source_document_type == "grobid_tei_from_pdf"
    assert document.spans[0].extraction_artifact_id == "grobid-artifact-1"
    assert document.spans[0].intermediate_artifact_path == str(path)


def test_pdf_text_layer_is_not_direct_source_span_input() -> None:
    FIXTURE_ROOT.mkdir(parents=True, exist_ok=True)
    path = FIXTURE_ROOT / "paper.pdf"
    path.write_bytes(b"%PDF text-layer bytes")

    with pytest.raises(UnsupportedDocumentError):
        load_source_document(
            path,
            document_type="pdf_text_layer",
            paper_id="p1",
            work_family_id="wf1",
            snapshot_id="snap-2020",
            cutoff_visible=True,
        )
