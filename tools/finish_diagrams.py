import colorsys
import json
import re
from html import escape
from pathlib import Path

from tools.settings import ROOT

DIAGRAMS = ROOT / "docs" / "diagrams"
CHARCOAL, CREAM = (28, 27, 26), (253, 248, 237)
BRICK = {"light": (147, 48, 42), "dark": (232, 161, 150)}
STRONG = {"light": 0.12, "dark": 0.86}
MARK = '<svg data-finished="" '
STORY_SECONDS, PAN_SECONDS, SLOT_SECONDS = 10, 1.4, 0.7
LOOP = re.compile(r"(sf-(?:light|dark)-\d+) [\d.]+s linear infinite")
OVERVIEW = re.compile(r"#camera-[\w-]+\{transform:(translate\([^)]*\) scale\([^)]*\))!important")
CAMERA = re.compile(r"(:is\(#camera-[\w-]+\)\{animation:)([^}]*)")
EDGE = re.compile(r'<path [^>]*data-edge-id="([^"]+)"[^>]* d="([^"]+)"')
STILL = "@media(prefers-reduced-motion:reduce)"
TOKENS = '<g data-story-tokens="">'
CAPTIONS = '<g data-story-layer="captions">'
COLOUR = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])|rgba?\((\d+), ?(\d+), ?(\d+)")


def blend(low: tuple[int, ...], high: tuple[int, ...], share: float) -> tuple[int, ...]:
    return tuple(round(a + (b - a) * share) for a, b in zip(low, high, strict=True))


def recolour(channels: list[int], theme: str) -> tuple[int, ...]:
    red, green, blue = channels
    hue, lightness, _ = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
    vividness = (max(red, green, blue) - min(red, green, blue)) / 255
    if vividness > 0.35 and (hue > 0.92 or hue < 0.02):
        return BRICK[theme]
    return blend(CHARCOAL, CREAM, STRONG[theme] if vividness > 0.35 else lightness)


def convert(svg: str, theme: str) -> str:
    def replace(match: re.Match[str]) -> str:
        if match[1]:
            channels = [int(match[1]), int(match[2]), int(match[3])]
            red, green, blue = recolour(channels, theme)
            return f"{match[0].split('(')[0]}({red}, {green}, {blue}"
        digits = match[0][1:]
        digits = digits if len(digits) == 6 else "".join(digit * 2 for digit in digits)
        channels = [int(digits[index : index + 2], 16) for index in (0, 2, 4)]
        return "#" + "".join(f"{channel:02x}" for channel in recolour(channels, theme))

    return COLOUR.sub(replace, svg)


def edge_depths(edges: list[dict[str, str]]) -> dict[str, int]:
    targets = {edge["to"] for edge in edges}
    reached = {edge["from"]: 0 for edge in edges if edge["from"] not in targets}
    for _ in edges:
        for edge in edges:
            if edge["from"] in reached:
                reached.setdefault(edge["to"], reached[edge["from"]] + 1)
    return {edge["id"]: reached[edge["from"]] for edge in edges}


def travelling_dots(svg: str, depths: dict[str, int], colour: str) -> str:
    slots = max(depths.values()) + 1
    cycle = round(slots * SLOT_SECONDS, 2)
    dots = []
    for edge, path in EDGE.findall(svg):
        start, end = max(depths[edge] / slots, 0.001), min((depths[edge] + 1) / slots, 0.999)
        for wave in (0, cycle / 2):
            begin = STORY_SECONDS + PAN_SECONDS + wave
            timing = f'dur="{cycle}s" begin="{begin:.2f}s" repeatCount="indefinite"'
            dots.append(
                f'<circle data-story-token="" r="6" fill="{colour}" opacity="0">'
                f'<animateMotion {timing} calcMode="linear" keyPoints="0;0;1;1" '
                f'keyTimes="0;{start:.3f};{end:.3f};1" path="{path}"/>'
                f'<animate attributeName="opacity" {timing} calcMode="discrete" values="0;1;0" '
                f'keyTimes="0;{start:.3f};{end:.3f}"/></circle>'
            )
    return "".join(dots)


def pace(svg: str, title: str, edges: list[dict[str, str]], theme: str) -> str:
    overview = OVERVIEW.search(svg)
    if overview is None:
        raise ValueError("The diagram has no overview position")
    ink = "#%02x%02x%02x" % (CHARCOAL if theme == "light" else CREAM)
    rules = (
        f"@keyframes overview{{to{{transform:{overview[1]}}}}}"
        "@keyframes leave{to{opacity:0}}@keyframes arrive{to{opacity:1}}"
        ".caption-body{display:none}"
        f'[data-story-layer="captions"]{{animation:leave .3s {STORY_SECONDS}s forwards}}'
        f"#overview-title{{animation:arrive .5s {STORY_SECONDS + 0.5}s forwards}}"
    )
    heading = (
        f'<text id="overview-title" x="30" y="52" font-size="24" font-weight="650" fill="{ink}" opacity="0">'
        f"{escape(title)}</text>"
    )
    svg = LOOP.sub(rf"\1 {STORY_SECONDS}s linear forwards", svg)
    svg = CAMERA.sub(rf"\1\2,overview {PAN_SECONDS}s {STORY_SECONDS}s ease-in-out forwards", svg)
    svg = svg.replace(STILL, rules + STILL, 1)
    svg = svg.replace(TOKENS, TOKENS + travelling_dots(svg, edge_depths(edges), ink), 1)
    return svg.replace(CAPTIONS, heading + CAPTIONS, 1)


def finish(path: Path, theme: str) -> str:
    stem = path.name.removesuffix(f"-{theme}.svg")
    title = json.loads((DIAGRAMS / f"{stem}.story.json").read_text(encoding="utf-8"))["title"]
    edges = json.loads((DIAGRAMS / f"{stem}.workflow.json").read_text(encoding="utf-8"))["edges"]
    svg = convert(path.read_text(encoding="utf-8"), theme)
    return pace(svg, title, edges, theme).replace("<svg ", MARK, 1)


if __name__ == "__main__":
    for diagram_theme in ("light", "dark"):
        for path in DIAGRAMS.glob(f"*-{diagram_theme}.svg"):
            if MARK not in path.read_text(encoding="utf-8"):
                path.write_text(finish(path, diagram_theme), encoding="utf-8", newline="\n")
