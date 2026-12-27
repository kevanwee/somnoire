from pathlib import Path

import matter
import pytest

ROOT = Path(__file__).resolve().parent.parent
BUILT_IN = ROOT / "skills" / "matter" / "workflows"
TENANCY = "1. Confirm it. Log `source-identified`.\n2. Use **playbook-review**. Log `clauses-read`.\n"


@pytest.fixture
def own(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "own"
    folder.mkdir()
    monkeypatch.setattr(matter, "OWN_WORKFLOWS", folder)
    return folder


@pytest.mark.parametrize("name", matter.WORKFLOWS)
def test_checks_are_read_from_the_text_as_declared(name: str) -> None:
    found = matter.own_workflow(BUILT_IN / f"{name}.md")["checks"]
    assert set(found) == set(matter.WORKFLOWS[name]["checks"])


def test_own_workflow_sets_the_checks_and_components(own: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (own / "tenancy-review.md").write_text(TENANCY, encoding="utf-8")
    assert matter.main(["workflows"]) == 0
    assert "checks: source-identified, clauses-read" in capsys.readouterr().out
    matter.main(["tools", "tenancy-review"])
    assert "playbook-review" in capsys.readouterr().out


def test_file_saved_by_notepad_with_a_byte_order_mark_is_read(own: Path) -> None:
    (own / "tenancy-review.md").write_text("Log `clauses-read`.", encoding="utf-8-sig")
    assert matter.main(["workflows"]) == 0


def test_own_workflow_replaces_the_built_in_one(own: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (own / "nda-triage.md").write_text(TENANCY, encoding="utf-8")
    matter.main(["workflows"])
    output = capsys.readouterr().out
    assert "nda-triage (replaces the built-in workflow)" in output
    assert "BUILT-IN  nda-triage" not in output


def test_editing_a_workflow_does_not_remove_a_check_from_an_open_matter(
    own: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    workflow = own / "tenancy-review.md"
    workflow.write_text(TENANCY, encoding="utf-8")
    record = str(tmp_path / "record")
    matter.main(["open", record, "--workflow", "tenancy-review", "--instruction", "Review it"])
    workflow.write_text("Log `source-identified`.", encoding="utf-8")
    assert matter.main(["ready", record]) == 1
    assert "clauses-read" in capsys.readouterr().out


@pytest.mark.parametrize("text", ["Read it.", "Log `decision`."], ids=["no-checks", "reserved-name"])
def test_unusable_workflow_is_reported(own: Path, capsys: pytest.CaptureFixture[str], text: str) -> None:
    (own / "broken.md").write_text(text, encoding="utf-8")
    assert matter.main(["workflows"]) == 1
    assert "UNUSABLE" in capsys.readouterr().out


def test_unknown_workflow_is_refused(own: Path, tmp_path: Path) -> None:
    assert matter.main(["open", str(tmp_path), "--workflow", "absent", "--instruction", "x"]) == 2
