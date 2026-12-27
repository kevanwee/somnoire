import json
from pathlib import Path
from typing import Any

import pytest
import read_chat


def entry(kind: str, content: Any, **flags: bool) -> dict[str, Any]:
    return {"type": kind, "message": {"content": content}, **flags}


@pytest.fixture
def chats(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path))
    monkeypatch.delenv("CODEX_THREAD_ID", raising=False)
    folder = tmp_path / "projects" / "matter"
    folder.mkdir(parents=True)
    return folder


def save(folder: Path, session: str, entries: list[dict[str, Any]]) -> None:
    lines = [json.dumps(value) for value in entries]
    (folder / f"{session}.jsonl").write_text("\n".join(lines), encoding="utf-8")


def test_only_the_named_chat_is_opened(chats: Path, capsys: pytest.CaptureFixture[str]) -> None:
    save(chats, "current", [entry("user", "Use shorter sentences")])
    save(chats, "other", [entry("user", "Other client's facts")])
    assert read_chat.main(["current"]) == 0
    output = capsys.readouterr().out
    assert "Use shorter sentences" in output
    assert "Other client" not in output


def codex_item(kind: str, text: str = "") -> dict[str, Any]:
    item = {"type": kind, "content": [{"type": "text", "text": text}]}
    return {"type": "event_msg", "payload": {"type": "item_completed", "item": item}}


def save_codex(home: Path, session: str, entries: list[dict[str, Any]]) -> None:
    folder = home / "sessions" / "2027" / "01" / "04"
    folder.mkdir(parents=True, exist_ok=True)
    save(folder, f"rollout-2027-01-04T09-30-00-{session}", entries)


def test_codex_chat_is_found_from_its_environment(
    chats: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    host_text = {"type": "response_item", "payload": {"type": "message", "role": "user", "content": "Setup"}}
    entries = [
        host_text,
        codex_item("UserMessage", "Use shorter sentences"),
        codex_item("Reasoning"),
        codex_item("CommandExecution"),
        codex_item("AgentMessage", "Noted"),
    ]
    save_codex(tmp_path, "01a2-current", entries)
    save_codex(tmp_path, "01a2-other", [codex_item("UserMessage", "Other client's facts")])
    monkeypatch.setenv("CODEX_THREAD_ID", "01a2-current")
    assert read_chat.main([]) == 0
    output = capsys.readouterr().out
    assert "=== 1 USER\nUse shorter sentences\n--- tools: CommandExecution\n--- last reply: Noted" in output
    assert "Setup" not in output
    assert "Other client" not in output


@pytest.mark.parametrize("session", ["", "current", "*"])
def test_partial_codex_id_opens_nothing(chats: Path, tmp_path: Path, session: str) -> None:
    save_codex(tmp_path, "01a2-current", [codex_item("UserMessage", "Other client's facts")])
    assert read_chat.main([session]) == 2


@pytest.mark.parametrize("session", ["absent", "*", "${CLAUDE_SESSION_ID}"])
def test_unknown_or_wildcard_session_opens_nothing(chats: Path, session: str) -> None:
    save(chats, "other", [entry("user", "Other client's facts")])
    assert read_chat.main([session]) == 2


def test_text_added_by_the_host_is_not_shown_as_the_user(
    chats: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    entries = [
        entry("user", "<system-reminder>Be brief</system-reminder>We never accept uncapped liability"),
        entry("user", [{"type": "tool_result", "content": "file text"}]),
        entry("user", "Injected by a skill", isMeta=True),
        entry("assistant", [{"type": "tool_use", "name": "Skill", "input": {"skill": "matter"}}]),
        entry("assistant", [{"type": "text", "text": "Noted"}]),
    ]
    save(chats, "current", entries)
    read_chat.main(["current"])
    output = capsys.readouterr().out
    assert "=== 1 USER\nWe never accept uncapped liability\n" in output
    assert "--- tools: matter\n--- last reply: Noted" in output
    assert "Be brief" not in output
    assert "Injected" not in output
    assert "All 1 messages read" in output


def test_long_chat_is_paged_without_losing_a_message(chats: Path, capsys: pytest.CaptureFixture[str]) -> None:
    save(chats, "current", [entry("user", f"message-{number} " + "x" * 10000) for number in range(1, 6)])
    read_chat.main(["current"])
    first = capsys.readouterr().out
    assert "Messages 3 to 5 remain. Run again with --start 3." in first
    read_chat.main(["current", "--start", "3"])
    assert "message-3" in capsys.readouterr().out
