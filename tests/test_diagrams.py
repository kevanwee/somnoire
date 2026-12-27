import json
from pathlib import Path

import pytest

from tools.finish_diagrams import DIAGRAMS, MARK, edge_depths

FINISHED = sorted(DIAGRAMS.glob("*-*.svg"))


@pytest.mark.parametrize("path", FINISHED, ids=lambda path: path.stem)
def test_diagram_plays_once_then_dots_follow_every_path(path: Path) -> None:
    svg = path.read_text(encoding="utf-8")
    source = DIAGRAMS / f"{path.stem.rsplit('-', 1)[0]}.workflow.json"
    edges = json.loads(source.read_text(encoding="utf-8"))["edges"]
    assert MARK in svg, "Run python -m tools.finish_diagrams"
    assert "linear infinite" not in svg
    assert svg.count("<animateMotion") == 2 * len(edges)


def test_branches_travel_together_and_later_steps_wait() -> None:
    edges = [
        {"id": "a", "from": "ask", "to": "choose"},
        {"id": "b", "from": "choose", "to": "own"},
        {"id": "c", "from": "choose", "to": "built"},
        {"id": "d", "from": "own", "to": "ready"},
    ]
    assert edge_depths(edges) == {"a": 0, "b": 1, "c": 1, "d": 2}
