import json
from typing import Any

from tools.settings import ROOT

COMPONENTS: dict[str, Any] = json.loads(
    (ROOT / "skills" / "matter" / "references" / "components.json").read_text(encoding="utf-8")
)
PLUGIN = ROOT / "command-line"
ALSO_NEEDS = {"oblig-register": ["sg-deadline"]}
SHELL = """#!/bin/sh
for python in python3 python; do
  if "$python" -c "import sys; sys.exit(sys.version_info < (3, 11))" 2>/dev/null; then
    exec "$python" "$(dirname "$0")/../run.py" "$(basename "$0")" "$@"
  fi
done
echo "This command needs Python 3.11 or later." >&2
exit 1
"""
WINDOWS = '@python "%~dp0..\\run.py" "%~n0" %*\r\n'


def requirement(name: str) -> str:
    component = COMPONENTS[name]
    return f"{component['package']} @ https://github.com/kevanwee/{name}/archive/{component['commit']}.zip"


def files() -> dict[str, str]:
    commands = {
        component["command"]: name for name, component in COMPONENTS.items() if "command" in component
    }
    packages = {
        command: [requirement(part) for part in [name, *ALSO_NEEDS.get(name, [])]]
        for command, name in commands.items()
    }
    return {
        "commands.json": json.dumps(packages, indent=2) + "\n",
        **{f"bin/{command}": SHELL for command in commands},
        **{f"bin/{command}.cmd": WINDOWS for command in commands},
    }


if __name__ == "__main__":
    (PLUGIN / "bin").mkdir(parents=True, exist_ok=True)
    for path, text in files().items():
        (PLUGIN / path).write_text(text, encoding="utf-8", newline="")
