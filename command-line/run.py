import json
import os
import shutil
import subprocess
import sys
import tempfile
from importlib import invalidate_caches
from importlib.metadata import distributions
from pathlib import Path

PACKAGES: dict[str, list[str]] = json.loads(
    (Path(__file__).resolve().parent / "commands.json").read_text(encoding="utf-8")
)
STORE = Path.home() / ".somnoire" / "commands"


def folder_for(command: str) -> Path:
    commit = PACKAGES[command][0].rsplit("/", 1)[1][:12]
    return STORE / f"{command}-{commit}-{sys.implementation.cache_tag}"


def set_up(command: str) -> Path:
    folder = folder_for(command)
    if folder.is_dir():
        return folder
    print(f"Setting up {command}. This happens once.", file=sys.stderr)
    STORE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STORE, ignore_cleanup_errors=True) as temporary:
        prepared = Path(temporary) / command
        options = ["--quiet", "--disable-pip-version-check", "--no-warn-conflicts", "--target", str(prepared)]
        install = [sys.executable, "-m", "pip", "install", *options, *PACKAGES[command]]
        result = subprocess.run(install, stdout=sys.stderr)
        if result.returncode:
            sys.exit(f"{command} could not be set up. It needs pip and access to pypi.org and github.com.")
        try:
            os.replace(prepared, folder)
        except OSError:
            if not folder.is_dir():
                raise
    for older in STORE.glob(f"{command}-????????????-{sys.implementation.cache_tag}"):
        if older != folder:
            shutil.rmtree(older, ignore_errors=True)
    return folder


def main(command: str, arguments: list[str]) -> int:
    folder = str(set_up(command))
    sys.path.insert(0, folder)
    invalidate_caches()
    entry = next(
        entry
        for distribution in distributions(path=[folder])
        for entry in distribution.entry_points
        if entry.group == "console_scripts" and entry.name == command
    )
    sys.argv = [command, *arguments]
    return int(entry.load()() or 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:]))
