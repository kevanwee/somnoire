from datetime import date, timedelta
from pathlib import Path

import intake
import pytest

WORDS = ["--due-words", "by then"]


@pytest.fixture(autouse=True)
def register(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "intake" / "register.tsv"
    monkeypatch.setattr(intake, "REGISTER", path)
    return path


def add(request: str = "Can we sign this NDA?", *extra: str) -> int:
    entry = ["--requester", "Sales", "--request", request, "--type", "nda", "--route", "prepare"]
    return intake.main(["add", *entry, "--owner", "Commercial counsel", *extra])


def test_open_requests_are_listed_by_due_date(capsys: pytest.CaptureFixture[str]) -> None:
    today = date.today()
    add("No date")
    add("Later", "--due", (today + timedelta(days=9)).isoformat(), *WORDS)
    add("Late", "--due", (today - timedelta(days=1)).isoformat(), *WORDS)
    capsys.readouterr()
    assert intake.main(["list"]) == 0
    shown = capsys.readouterr().out
    assert shown.startswith("OVERDUE")
    assert shown.index(": Late\n") < shown.index(": Later\n") < shown.index(": No date\n")


def test_request_due_today_is_not_overdue(capsys: pytest.CaptureFixture[str]) -> None:
    add("Today", "--due", date.today().isoformat(), *WORDS)
    intake.main(["list"])
    assert "OVERDUE" not in capsys.readouterr().out


def test_request_is_not_done_until_a_lawyer_is_named(capsys: pytest.CaptureFixture[str]) -> None:
    add()
    assert intake.main(["update", "R1", "--status", "done"]) == 2
    assert "--approved-by" in capsys.readouterr().out
    assert intake.main(["update", "R1", "--status", "done", "--approved-by", "A Lawyer"]) == 0
    intake.main(["list"])
    assert "No open requests." in capsys.readouterr().out


def test_waiting_request_says_what_is_missing(capsys: pytest.CaptureFixture[str]) -> None:
    assert add("Look at this", "--status", "waiting") == 2
    assert add("Look at this", "--status", "waiting", "--missing", "the document") == 0
    intake.main(["list"])
    assert "missing: the document" in capsys.readouterr().out


def test_update_keeps_other_details_and_the_earlier_entry(register: Path) -> None:
    add()
    intake.main(["update", "R1", "--owner", "Privacy counsel"])
    assert intake.latest_entries()["R1"]["request"] == "Can we sign this NDA?"
    assert intake.latest_entries()["R1"]["owner"] == "Privacy counsel"
    assert "Commercial counsel" in register.read_text(encoding="utf-8")


def test_new_request_after_updates_gets_the_next_number() -> None:
    add()
    intake.main(["update", "R1", "--status", "in-progress"])
    add()
    assert list(intake.latest_entries()) == ["R1", "R2"]


def test_message_with_tabs_quotes_and_new_lines_stays_one_entry() -> None:
    add('Is "best efforts"\tok?\n\nThanks, 陈')
    assert intake.latest_entries()["R1"]["request"] == 'Is "best efforts" ok? Thanks, 陈'


def test_unknown_or_empty_update_is_refused() -> None:
    add()
    assert intake.main(["update", "R9", "--status", "done"]) == 2
    assert intake.main(["update", "R1"]) == 2


def test_impossible_date_is_refused() -> None:
    with pytest.raises(SystemExit):
        add("When?", "--due", "2027-02-30")


def test_due_date_needs_the_words_that_set_it(capsys: pytest.CaptureFixture[str]) -> None:
    assert add("Sign it", "--due", "2027-01-08") == 2
    assert add("Sign by Friday", "--due", "2027-01-08", "--due-words", "by Friday") == 0
    assert "due Fri 2027-01-08" in capsys.readouterr().out
    assert intake.main(["update", "R1", "--due", "2027-01-15"]) == 2


def test_escalated_request_says_why() -> None:
    assert add("Letter", "--route", "escalate") == 2
    assert add("Letter", "--route", "escalate", "--note", "From: the regulator") == 0


@pytest.mark.parametrize("status", ["closed", "done"], ids=["unknown-status", "done-without-a-lawyer"])
def test_register_edited_by_hand_is_reported(register: Path, status: str) -> None:
    add()
    register.write_text(register.read_text(encoding="utf-8").replace("to-do", status), encoding="utf-8")
    assert intake.main(["list"]) == 2


def test_own_rules_replace_the_starter_rules(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    own = tmp_path / "intake-rules.md"
    monkeypatch.setattr(intake, "OWN_RULES", own)
    assert intake.main(["rules"]) == 0
    assert capsys.readouterr().out.startswith("STARTER RULES")
    own.write_text("Fallback owner: Sam", encoding="utf-8")
    assert intake.main(["rules"]) == 0
    shown = capsys.readouterr().out
    assert shown.startswith("YOUR OWN RULES")
    assert "Fallback owner: Sam" in shown
