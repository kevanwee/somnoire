import subprocess
import zipfile
from pathlib import Path

import pytest
import run

from tools.build_commands import PLUGIN, files
from tools.settings import ROOT

WHEEL = {
    "demo.py": "import sys\n\ndef main():\n    print(sys.argv)\n    return 3\n",
    "demo-1.0.dist-info/METADATA": "Metadata-Version: 2.1\nName: demo\nVersion: 1.0\n",
    "demo-1.0.dist-info/WHEEL": "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
    "demo-1.0.dist-info/entry_points.txt": "[console_scripts]\ndemo = demo:main\n",
    "demo-1.0.dist-info/RECORD": "",
}


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    wheel = tmp_path / "demo-1.0-py3-none-any.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        for name, text in WHEEL.items():
            archive.writestr(name, text)
    monkeypatch.setattr(run, "STORE", tmp_path / "store")
    monkeypatch.setattr(run, "PACKAGES", {"demo": [wheel.as_posix()]})
    monkeypatch.setenv("PIP_NO_INDEX", "1")
    return wheel


def test_commands_match_the_registered_commits() -> None:
    current = {name: (PLUGIN / name).read_text(encoding="utf-8") for name in files()}
    expected = {name: text.replace("\r\n", "\n") for name, text in files().items()}
    assert current == expected, "Run python -m tools.build_commands"


def test_shell_commands_can_be_executed_after_a_clone() -> None:
    listed = subprocess.run(
        ["git", "ls-files", "--stage", "command-line/bin"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    modes = {line.split("\t")[1]: line.split()[0] for line in listed}
    assert modes
    assert [name for name, mode in modes.items() if not name.endswith(".cmd") and mode != "100755"] == []


def test_first_use_sets_the_command_up_and_later_uses_do_not(
    demo: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    assert run.main("demo", ["one", "two words"]) == 3
    first = capfd.readouterr()
    assert first.out.strip() == "['demo', 'one', 'two words']"
    assert "Setting up demo" in first.err
    demo.unlink()
    assert run.main("demo", []) == 3
    assert capfd.readouterr().err == ""


def test_a_failed_set_up_is_explained_and_leaves_nothing_behind(demo: Path) -> None:
    demo.unlink()
    with pytest.raises(SystemExit, match="demo could not be set up"):
        run.main("demo", [])
    assert list(run.STORE.iterdir()) == []


def test_a_new_version_replaces_the_old_one(demo: Path) -> None:
    old = run.STORE / run.folder_for("demo").name.replace("demo-1.0-py3", "0123456789ab")
    old.mkdir(parents=True)
    run.set_up("demo")
    assert list(run.STORE.iterdir()) == [run.folder_for("demo")]
