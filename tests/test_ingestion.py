from __future__ import annotations

import pytest
from pydantic import ValidationError

from tmmr.ingestion import SourceDocument, SourceSpanBuilder, TextSourceNormalizer
from tmmr.schemas import SourceSpan


def _spans_for(document: SourceDocument) -> list[SourceSpan]:
    sections = TextSourceNormalizer().normalize(document)
    return SourceSpanBuilder(max_chars=120).build_spans(
        sections=sections,
        snapshot_id="snap-2020",
        cutoff_visible=True,
        source_path=document.source_path,
        source_artifact_hash=document.content_hash,
        intermediate_artifact_path=document.intermediate_artifact_path,
        intermediate_artifact_hash=document.intermediate_artifact_hash,
    )


def test_plain_text_document_produces_source_spans() -> None:
    document = SourceDocument(
        raw_document_id="raw-txt",
        paper_id="p1",
        work_family_id="wf1",
        document_type="plain_text",
        text="Abstract:\nPassivation improves perovskite stability.\nConclusion:\nFuture work should test buried interfaces.",
    )

    spans = _spans_for(document)

    assert {span.canonical_section_type for span in spans} == {"abstract", "conclusion"}
    assert all(span.source_document_type == "plain_text" for span in spans)


def test_jats_xml_document_produces_source_spans() -> None:
    document = SourceDocument(
        raw_document_id="raw-jats",
        paper_id="p1",
        work_family_id="wf1",
        document_type="jats_xml",
        text="""
        <article>
          <front><article-meta><abstract><p>Interfaces control voltage loss.</p></abstract></article-meta></front>
          <body><sec><title>Introduction</title><p>Mobile ions amplify interfacial recombination.</p></sec></body>
        </article>
        """,
    )

    spans = _spans_for(document)

    assert [span.canonical_section_type for span in spans] == ["abstract", "introduction"]


def test_tei_xml_document_produces_source_spans() -> None:
    document = SourceDocument(
        raw_document_id="raw-tei",
        paper_id="p1",
        work_family_id="wf1",
        document_type="tei_xml",
        text="""
        <TEI><text><front><abstract><p>Additives reduce trap density.</p></abstract></front>
        <body><div><head>Outlook</head><p>Buried contact chemistry remains underexplored.</p></div></body></text></TEI>
        """,
    )

    spans = _spans_for(document)

    assert [span.canonical_section_type for span in spans] == ["abstract", "outlook"]


def test_s2orc_json_document_produces_source_spans() -> None:
    document = SourceDocument(
        raw_document_id="raw-json",
        paper_id="p1",
        work_family_id="wf1",
        document_type="s2orc_json",
        text=(
            '{"abstract": [{"text": "Moisture stress accelerates degradation."}], '
            '"body_text": [{"section": "Future Work", "text": "Encapsulation chemistry should be tested."}]}'
        ),
    )

    spans = _spans_for(document)

    assert [span.canonical_section_type for span in spans] == ["abstract", "future_work"]


def test_pdf_text_layer_must_be_converted_before_normalization() -> None:
    document = SourceDocument(
        raw_document_id="raw-pdf",
        paper_id="p1",
        work_family_id="wf1",
        document_type="pdf_text_layer",
        text="%PDF bytes stay upstream",
    )

    with pytest.raises(ValueError):
        TextSourceNormalizer().normalize(document)


def test_grobid_tei_from_pdf_requires_intermediate_artifact_reference() -> None:
    document = SourceDocument(
        raw_document_id="raw-grobid",
        paper_id="p1",
        work_family_id="wf1",
        document_type="grobid_tei_from_pdf",
        text="<TEI><text><front><abstract><p>Readable PDF text became TEI.</p></abstract></front></text></TEI>",
    )
    sections = TextSourceNormalizer().normalize(document)

    with pytest.raises(ValidationError):
        SourceSpanBuilder().build_spans(
            sections=sections,
            snapshot_id="snap-2020",
            cutoff_visible=True,
        )
