import json
import zipfile
from pathlib import Path
from typing import Any

import build_brief
import flow
import pytest

ROOT = Path(__file__).resolve().parent.parent
CLAUSE = "The Tenant bears all repairs"


def finding(**changes: Any) -> dict[str, Any]:
    return {"rating": "high", "title": "Repairs", "explanation": "Unlimited", **changes}


def build(folder: Path, *sections: dict[str, Any], **changes: Any) -> int:
    content = {
        "title": "Tenancy",
        "conclusion": "Do not sign",
        "decisions": [],
        "not_checked": ["The inventory"],
        "sources": {"lease": "lease.txt"},
        "sections": list(sections),
        **changes,
    }
    (folder / "brief.json").write_text(json.dumps(content), encoding="utf-8")
    return build_brief.main([str(folder / "brief.json"), "--out", str(folder / "brief.html")])


def findings(*items: dict[str, Any]) -> dict[str, Any]:
    return {"kind": "findings", "title": "Issues", "items": list(items)}


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    text = f"4. {CLAUSE},\nincluding the landlord\u2019s roof."
    (tmp_path / "lease.txt").write_text(text, encoding="utf-8")
    return tmp_path


def page(folder: Path) -> str:
    return (folder / "brief.html").read_text(encoding="utf-8")


def test_quotation_is_matched_across_line_breaks_and_curly_quotes(folder: Path) -> None:
    quote = f"{CLAUSE}, including the landlord's roof."
    assert build(folder, findings(finding(quote=quote, source="lease", place="clause 4"))) == 0
    assert "1 of 1 quotations were matched" in page(folder)


def test_altered_quotation_stops_the_page(folder: Path, capsys: pytest.CaptureFixture[str]) -> None:
    altered = finding(quote="The Tenant bears minor repairs", source="lease", place="clause 4")
    assert build(folder, findings(altered)) == 2
    assert "not in the source, word for word" in capsys.readouterr().out
    assert not (folder / "brief.html").exists()


def test_quotation_from_word_is_confirmed_when_split_between_runs(folder: Path) -> None:
    space = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    body = f"<w:p><w:r><w:t>{CLAUSE[:9]}</w:t></w:r><w:r><w:t>{CLAUSE[9:]}</w:t></w:r></w:p>"
    with zipfile.ZipFile(folder / "lease.docx", "w") as package:
        package.writestr("word/document.xml", f'<w:document xmlns:w="{space}">{body}</w:document>')
    item = finding(quote=CLAUSE, source="lease", place="clause 4")
    assert build(folder, findings(item), sources={"lease": "lease.docx"}) == 0


def test_quotation_from_an_unreadable_file_is_disclosed(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (folder / "lease.pdf").write_bytes(b"%PDF")
    item = finding(quote=CLAUSE, source="lease", place="clause 4")
    assert build(folder, findings(item), sources={"lease": "lease.pdf"}) == 0
    assert "DISCLOSE  1 quotations" in capsys.readouterr().out
    assert "Quotation not confirmed by tool" in page(folder)


def test_finding_without_a_quotation_is_labelled_an_inference(folder: Path) -> None:
    assert build(folder, findings(finding())) == 0
    assert "This is an inference" in page(folder)


def test_document_text_cannot_become_page_code(folder: Path) -> None:
    assert build(folder, findings(finding(title="<script>alert(1)</script>"))) == 0
    assert "<script" not in page(folder)


def test_changed_words_are_marked(folder: Path) -> None:
    before, after = build_brief.marked_changes("Two months rent", "Three months rent")
    assert (before, after) == ("<del>Two</del> months rent", "<ins>Three</ins> months rent")


@pytest.mark.parametrize(
    "section",
    [
        findings(finding(colour="red")),
        findings(finding(rating="severe")),
        findings(finding(source="lease")),
        {"kind": "chart", "title": "x"},
        {
            "kind": "comparison",
            "title": "x",
            "columns": ["A", "B"],
            "rows": [{"label": "Rent", "effect": "same", "cells": [{"text": "one"}]}],
        },
    ],
    ids=["unknown-field", "unknown-rating", "source-without-quote", "unknown-section", "missing-cell"],
)
def test_content_that_would_be_dropped_is_refused(folder: Path, section: dict[str, Any]) -> None:
    assert build(folder, section) == 2


def test_existing_page_is_not_replaced(folder: Path) -> None:
    assert build(folder) == 0
    assert build(folder) == 2


def test_text_is_readable_before_any_animation_runs() -> None:
    frames = build_brief.STYLES.read_text(encoding="utf-8").split("@keyframes", 1)[1].split("@media", 1)[0]
    assert "opacity" not in frames


STEPS = [{"id": name, "kind": "step", "label": name} for name in "abc"]


@pytest.mark.parametrize(
    ("links", "message"),
    [
        ([("a", "b"), ("b", "c"), ("c", "a")], "loops back"),
        ([("a", "b")], "not linked"),
        ([("a", "b"), ("b", "z")], "do not exist"),
    ],
    ids=["loop", "orphan", "unknown-step"],
)
def test_misleading_flow_is_refused(links: list[tuple[str, str]], message: str) -> None:
    with pytest.raises(flow.FlowError, match=message):
        flow.draw_flow("x", STEPS, [{"from": start, "to": end} for start, end in links])


def test_published_example_builds(tmp_path: Path) -> None:
    source = ROOT / "docs" / "examples" / "tenancy" / "brief.json"
    assert build_brief.main([str(source), "--out", str(tmp_path / "brief.html")]) == 0
