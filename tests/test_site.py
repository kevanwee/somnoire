import json
import re

import pytest

from tools.build_site import SITE_DATA, components, site_data, skills, workflows
from tools.settings import ROOT

GUIDE = (ROOT / "docs" / "guide.html").read_text(encoding="utf-8")
LANDING = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
MISSING = (ROOT / "docs" / "404.html").read_text(encoding="utf-8")
PRIVACY = (ROOT / "docs" / "privacy.html").read_text(encoding="utf-8")
TERMS = (ROOT / "docs" / "terms.html").read_text(encoding="utf-8")


def test_site_data_is_current() -> None:
    message = "Run python -m tools.build_site"
    assert SITE_DATA.read_text(encoding="utf-8") == site_data(), message


def test_site_lists_the_whole_stack() -> None:
    folders = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
    assert {skill["name"] for skill in skills()} == folders
    used = {name for workflow in workflows() for name in workflow["components"]}
    assert used <= {component["name"] for component in components()}


PAGES = {"landing": LANDING, "guide": GUIDE, "404": MISSING, "privacy": PRIVACY, "terms": TERMS}


@pytest.mark.parametrize("page", PAGES.values(), ids=PAGES.keys())
def test_every_local_link_leads_somewhere(page: str) -> None:
    links = re.findall(r'(?:src|href)="(?!https?:)([^"$#]*)#?([^"$]*)"', page)
    assert links
    names = {name.removeprefix("/somnoire/") or "index.html" for name, _ in links if name}
    assert [name for name in names if not (ROOT / "docs" / name).is_file()] == []
    targets = [(GUIDE if name == "guide.html" else page, anchor) for name, anchor in links if anchor]
    assert [anchor for text, anchor in targets if f'id="{anchor}"' not in text] == []


def test_routing_diagram_counts_every_workflow() -> None:
    diagrams = ROOT / "docs" / "diagrams"
    boxes = (diagrams / "routing.workflow.json").read_text(encoding="utf-8")
    story = (diagrams / "routing.story.json").read_text(encoding="utf-8")
    assert f'"{len(workflows())} kinds of work"' in boxes
    assert f"There are {len(workflows())}, from" in story


def test_missing_page_works_from_any_depth() -> None:
    assert re.findall(r'(?:src|href)="(?!https?:|/somnoire/)', MISSING) == []


def test_every_scene_has_a_figure() -> None:
    shapes = (ROOT / "docs" / "shapes.js").read_text(encoding="utf-8")
    figures = set(re.findall(r"^  (\w+): \{parts:", shapes, re.MULTILINE))
    assert set(re.findall(r'data-scene="(\w+)"', LANDING + MISSING)) == figures


def test_landing_page_installs_this_plugin() -> None:
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    plugin = marketplace["plugins"][0]["name"]
    assert LANDING.count(f"plugin install {plugin}@{marketplace['name']}") == 3
    assert LANDING.count("plugin marketplace add kevanwee/somnoire") == 3


def test_page_text_is_readable_before_any_animation_runs() -> None:
    frames = re.findall(r"@keyframes \w+\{(.*?)\}\}", GUIDE)
    assert frames
    assert [frame for frame in frames if "opacity:0" in frame or "visibility" in frame] == []
