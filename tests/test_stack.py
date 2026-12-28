import json
import re
import subprocess
from pathlib import Path

import pytest
from matter import COMPONENTS, DECISION, WORKFLOWS

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIRECTORY_FILE_LIMIT = 5 * 1024 * 1024
SKILLS = ROOT / "skills"
WORKFLOW_FOLDER = SKILLS / "matter" / "workflows"
PROCEDURES = {"hand-over", "resume"}
MARKDOWN = [*SKILLS.rglob("*.md"), *(ROOT / "docs").rglob("*.md"), ROOT / "README.md"]
OWN_SKILLS = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
COMPONENT_SKILLS = {skill for component in COMPONENTS.values() for skill in component["skills"]}


def test_every_workflow_has_a_file_and_a_definition() -> None:
    assert {path.stem for path in WORKFLOW_FOLDER.glob("*.md")} == set(WORKFLOWS) | PROCEDURES


@pytest.mark.parametrize("name", WORKFLOWS)
def test_workflow_text_names_its_checks_and_ends_with_hand_over(name: str) -> None:
    text = (WORKFLOW_FOLDER / f"{name}.md").read_text(encoding="utf-8")
    assert [check for check in WORKFLOWS[name]["checks"] if f"`{check}`" not in text] == []
    assert "[hand-over](hand-over.md)" in text
    assert DECISION not in WORKFLOWS[name]["checks"]


@pytest.mark.parametrize("name", WORKFLOWS)
def test_workflow_components_are_registered(name: str) -> None:
    assert set(WORKFLOWS[name]["components"]) <= set(COMPONENTS)


@pytest.mark.parametrize("path", sorted(SKILLS.rglob("*.md")), ids=lambda path: path.as_posix())
def test_bold_skill_names_exist(path: Path) -> None:
    names = set(re.findall(r"\*\*([a-z]+(?:-[a-z]+)*)\*\*", path.read_text(encoding="utf-8")))
    assert names <= OWN_SKILLS | COMPONENT_SKILLS


@pytest.mark.parametrize("path", MARKDOWN, ids=lambda path: path.relative_to(ROOT).as_posix())
def test_relative_links_resolve(path: Path) -> None:
    targets = re.findall(r"\]\((?!https?:|#)([^)#]+)", path.read_text(encoding="utf-8"))
    assert [target for target in targets if not (path.parent / target).exists()] == []


@pytest.mark.parametrize("path", sorted(SKILLS.glob("*/SKILL.md")), ids=lambda path: path.parent.name)
def test_files_a_skill_names_are_in_its_own_folder(path: Path) -> None:
    own_file = r"(?<![\w./>-])(?:references|scripts|assets|workflows)/[\w./-]+\.\w+"
    named = re.findall(own_file, path.read_text(encoding="utf-8"))
    assert [name for name in named if not (path.parent / name).exists()] == []


def test_marketplace_uses_the_registered_commits() -> None:
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    components = [plugin for plugin in marketplace["plugins"] if isinstance(plugin["source"], dict)]
    pinned = {plugin["name"]: plugin["source"]["sha"] for plugin in components}
    ours = {name: item["commit"] for name, item in COMPONENTS.items() if "marketplace" not in item}
    assert pinned == ours


def test_installing_somnoire_brings_every_component() -> None:
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    somnoire, *components = marketplace["plugins"]
    assert somnoire["name"] == "somnoire"
    assert somnoire["dependencies"] == [plugin["name"] for plugin in components]


@pytest.mark.parametrize("name", sorted(OWN_SKILLS))
def test_skill_folder_matches_its_name(name: str) -> None:
    assert f"\nname: {name}\n" in (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def test_both_plugin_manifests_agree() -> None:
    claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    portable = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    shared = ["name", "version", "description", "license"]
    assert [claude[key] for key in shared] == [portable[key] for key in shared]


def test_no_file_is_too_large_for_the_plugin_directory() -> None:
    listed = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, encoding="utf-8")
    files = [ROOT / name for name in listed.split("\0") if name]
    assert [path for path in files if path.stat().st_size > PLUGIN_DIRECTORY_FILE_LIMIT] == []
