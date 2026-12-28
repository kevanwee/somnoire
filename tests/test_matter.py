import zipfile
from pathlib import Path

import matter
import pytest


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    (tmp_path / "contract.txt").write_text("1. Term", encoding="utf-8")
    (tmp_path / "evidence.md").write_text("checked", encoding="utf-8")
    opening = ["open", str(tmp_path), "--workflow", "nda-triage", "--instruction", "Can we sign?"]
    assert matter.main(opening) == 0
    assert matter.main(["source", str(tmp_path), "contract.txt"]) == 0
    return tmp_path


def log(folder: Path, check: str, result: str, *extra: str) -> int:
    entry = ["--check", check, "--result", result, "--summary", "done", *extra]
    return matter.main(["log", str(folder), *entry])


def pass_all_checks(folder: Path) -> None:
    for check in matter.WORKFLOWS["nda-triage"]["checks"]:
        assert log(folder, check, "pass", "--evidence", "evidence.md", "--covers", "contract.txt") == 0


def test_ready_when_every_check_passes(folder: Path) -> None:
    pass_all_checks(folder)
    assert matter.main(["ready", str(folder)]) == 0


def test_blocked_when_a_check_was_never_recorded(folder: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert matter.main(["ready", str(folder)]) == 1
    assert "side-confirmed: not recorded" in capsys.readouterr().out


@pytest.mark.parametrize("name", ["contract.txt", "evidence.md"])
def test_blocked_when_a_file_changes_after_its_check(folder: Path, name: str) -> None:
    pass_all_checks(folder)
    (folder / name).write_text("changed", encoding="utf-8")
    assert matter.main(["ready", str(folder)]) == 1


def test_later_failure_overrides_earlier_pass(folder: Path) -> None:
    pass_all_checks(folder)
    log(folder, "quotations-match", "fail")
    assert matter.main(["ready", str(folder)]) == 1


def test_unchecked_item_is_disclosed(folder: Path, capsys: pytest.CaptureFixture[str]) -> None:
    pass_all_checks(folder)
    log(folder, "side-confirmed", "not-checked")
    assert matter.main(["ready", str(folder)]) == 0
    assert "DISCLOSE  side-confirmed" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("check", "result"),
    [
        ("quotations-match", "pass"),
        ("quotations-match", "noted"),
        ("invented-check", "fail"),
        ("decision", "pass"),
    ],
    ids=["pass-without-evidence", "check-noted-only", "unknown-check", "decision-cannot-pass"],
)
def test_invalid_entry_is_refused(folder: Path, check: str, result: str) -> None:
    assert log(folder, check, result) == 2


def test_blocked_without_source_documents(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    matter.main(["open", str(tmp_path), "--workflow", "chronology", "--instruction", "What happened?"])
    matter.main(["ready", str(tmp_path)])
    assert "no source documents recorded" in capsys.readouterr().out


def test_existing_record_is_not_replaced(folder: Path) -> None:
    assert matter.main(["open", str(folder), "--workflow", "deadline", "--instruction", "x"]) == 2


def test_source_cannot_be_replaced_silently(folder: Path) -> None:
    (folder / "contract.txt").write_text("2. New term", encoding="utf-8")
    assert matter.main(["source", str(folder), "contract.txt"]) == 2


def test_missing_command_prints_pinned_install(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("shutil.which", lambda command: None)
    assert matter.main(["tools", "deadline"]) == 1
    assert matter.COMPONENTS["sg-deadline"]["commit"] in capsys.readouterr().out


def test_an_installed_command_is_not_mistaken_for_an_installed_skill(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("shutil.which", lambda command: command)
    assert matter.main(["tools", "legal-question"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "COMMAND  citecheck: installed" in lines
    assert any(line.startswith("SKILL    singapore-legal-research: start it.") for line in lines)


def test_a_plugin_from_another_publisher_names_its_marketplace(capsys: pytest.CaptureFixture[str]) -> None:
    matter.main(["tools", "corporate"])
    printed = capsys.readouterr().out
    assert "/plugin marketplace add anthropics/claude-for-legal" in printed
    assert "/plugin install corporate-legal@claude-for-legal" in printed


def test_files_can_be_named_from_the_working_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "contract.txt").write_text("1. Term", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    matter.main(["open", "record", "--workflow", "nda-triage", "--instruction", "Can we sign?"])
    assert matter.main(["source", "record", "contract.txt"]) == 0
    assert matter.main(["source", "record", "absent.txt"]) == 2


WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def word_file(path: Path, *runs: tuple[str, str]) -> Path:
    body = "".join(f"<w:r><w:rPr>{look}</w:rPr><w:t>{text}</w:t></w:r>" for text, look in runs)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "word/document.xml",
            f'<w:document xmlns:w="{WORD}"><w:body><w:p>{body}</w:p></w:body></w:document>',
        )
    return path


@pytest.mark.parametrize(
    "look",
    ["<w:vanish/>", '<w:color w:val="FFFFFF"/>', '<w:sz w:val="2"/>'],
    ids=["formatted as hidden", "white on white", "one point type"],
)
def test_hidden_text_is_reported_when_a_word_file_is_recorded_or_read(
    folder: Path, look: str, capsys: pytest.CaptureFixture[str]
) -> None:
    word_file(folder / "msa.docx", ("Consent is needed.", ""), ("Consent is waived.", look))
    for command in (["source", str(folder), "msa.docx"], ["text", str(folder / "msa.docx")]):
        assert matter.main(command) == 0
        printed = capsys.readouterr().out
        assert "WARNING: Text a reader cannot see" in printed
        assert '"Consent is waived."' in printed


def test_ordinary_text_has_no_warning(folder: Path, capsys: pytest.CaptureFixture[str]) -> None:
    word_file(folder / "msa.docx", ("Consent is needed.", ""))
    matter.main(["text", str(folder / "msa.docx"), str(folder / "contract.txt")])
    printed = capsys.readouterr().out
    assert "Consent is needed." in printed
    assert "1. Term" in printed
    assert "WARNING" not in printed


def test_a_file_that_cannot_be_read_is_not_passed_over(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in ("broken.docx", "scan.pdf"):
        (folder / name).write_bytes(b"%PDF")
        assert matter.main(["text", str(folder / name)]) == 2
        assert name in capsys.readouterr().out
