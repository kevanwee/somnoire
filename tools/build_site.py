import json
import re
from typing import Any

from tools.settings import ROOT

MATTER = ROOT / "skills" / "matter"
DIAGRAMS = ROOT / "docs" / "diagrams"
SITE_DATA = ROOT / "docs" / "site-data.js"
WORKFLOW_ROW = re.compile(r"^\| (.+?) \| \[([a-z-]+)\]\(workflows/", re.MULTILINE)
SKILL_ROW = re.compile(r"^\| `([a-z-]+)` \| (.+?) \|$", re.MULTILINE)


def load(path: str) -> Any:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def workflows() -> list[dict[str, Any]]:
    details = load("skills/matter/references/workflows.json")
    table = (MATTER / "SKILL.md").read_text(encoding="utf-8")
    return [
        {
            "name": name,
            "request": request,
            "components": details[name]["components"],
            "checks": details[name]["checks"],
        }
        for request, name in WORKFLOW_ROW.findall(table)
    ]


def components() -> list[dict[str, Any]]:
    details = load("skills/matter/references/components.json")
    return [
        {
            "name": name,
            "purpose": item["purpose"],
            "access": item["access"],
            "command": item.get("command", ""),
        }
        for name, item in details.items()
    ]


def skills() -> list[dict[str, str]]:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    return [{"name": name, "use": use} for name, use in SKILL_ROW.findall(readme)]


def walkthroughs() -> dict[str, list[dict[str, str]]]:
    return {
        path.name.removesuffix(".story.json"): [
            {"title": step["title"], "body": step["body"]}
            for step in json.loads(path.read_text(encoding="utf-8"))["steps"]
        ]
        for path in sorted(DIAGRAMS.glob("*.story.json"))
    }


def site_data() -> str:
    data = {
        "workflows": workflows(),
        "components": components(),
        "skills": skills(),
        "walkthroughs": walkthroughs(),
    }
    return f"const STACK = {json.dumps(data, indent=1, ensure_ascii=False)};\n"


if __name__ == "__main__":
    SITE_DATA.write_text(site_data(), encoding="utf-8", newline="\n")
