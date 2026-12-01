#!/usr/bin/env python3
"""Draw the README boards: assets/hero.svg, pieces.svg, limits.svg.

GitHub shows each file through an img tag, so motion is CSS and SMIL inside
the SVG. The static drawing is the figure. Animation only brings the active
part forward, and it stops under prefers-reduced-motion.

Numbers are the ones in the README, the program header, or the simulator
print from chassis_plate_acrylic.nc. Nothing new is claimed.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

PAPER = "#07090f"
PANEL = "#0c121b"
LINE = "#243246"
INK = "#f4f1ea"
MUTED = "#93a0b0"
DIM = "#66778a"
STEEL = "#7f93a3"
MEMBER = "#c5d0d8"
HOT = "#9fd8dc"
HOT_SOFT = "#d8f7f6"
SAND = "#d2c0a0"
SANS = '"Segoe UI", Helvetica, Arial, sans-serif'
SERIF = 'Georgia, Palatino, "Times New Roman", serif'
MONO = '"Segoe UI Mono", ui-monospace, Consolas, monospace'

LOCKED = (
    "chassis-plate-cnc",
    "160",
    "130",
    "15 mm",
    "Z-4.2",
    "0 mm2",
    "18.15",
    "17.61",
    "0.538",
    "7.5",
    "8000",
    "prefers-reduced-motion",
)

HYPE = (
    "passionate",
    "cutting-edge",
    "groundbreaking",
    "delve",
    "optimized",
    "showcase",
)

BOXES: list[tuple[float, float, float, float, str]] = []
BLOCKS: list[tuple[float, float, float, float, str]] = []

OUTLINE = [(15, 0), (145, 0), (160, 15), (160, 115), (145, 130), (15, 130), (0, 115), (0, 15)]
SLOT = [(78, 40), (82, 40), (82, 90), (78, 90)]
WINDOWS = [
    [(5, 55), (17, 55), (17, 61), (5, 61)],
    [(5, 70), (17, 70), (17, 76), (5, 76)],
    [(143, 55), (155, 55), (155, 61), (143, 61)],
    [(143, 70), (155, 70), (155, 76), (143, 76)],
]
TRIS = [
    [(60, 110), (100, 110), (80, 95)],
    [(60, 20), (100, 20), (80, 35)],
]


def reset_layout() -> None:
    BOXES.clear()
    BLOCKS.clear()


def width_of(body: str, size: float, kind: str) -> float:
    factor = {"mono": 0.62, "serif": 0.52, "sans": 0.50}[kind]
    return len(body) * size * factor


def text(
    x: float,
    y: float,
    body: str,
    cls: str,
    size: float,
    kind: str,
    anchor: str = "start",
    fill: str | None = None,
) -> str:
    wide = width_of(body, size, kind)
    if anchor == "middle":
        x0 = x - wide / 2
    elif anchor == "end":
        x0 = x - wide
    else:
        x0 = x
    BOXES.append((x0, y - size, x0 + wide, y + 3, body))
    extra = f' fill="{fill}"' if fill else ""
    anchor_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}"{anchor_attr}{extra}>{body}</text>'


def block(x0: float, y0: float, x1: float, y1: float, name: str) -> None:
    BLOCKS.append((x0, y0, x1, y1, name))


def overlaps() -> list[str]:
    found = []
    for i, item in enumerate(BOXES):
        for other in BOXES[i + 1 :]:
            if item[0] < other[2] - 1 and other[0] < item[2] - 1 and item[1] < other[3] - 1 and other[1] < item[3] - 1:
                found.append(f"text '{item[4]}' meets '{other[4]}'")
        for wall in BLOCKS:
            if item[0] < wall[2] - 1 and wall[0] < item[2] - 1 and item[1] < wall[3] - 1 and wall[1] < item[3] - 1:
                found.append(f"text '{item[4]}' meets {wall[4]}")
    return found


def assert_clear(name: str) -> None:
    hits = overlaps()
    reset_layout()
    if hits:
        raise SystemExit(name + "\n" + "\n".join(hits[:20]))


def poly(pts: list[tuple[float, float]]) -> str:
    body = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return body + " Z"


def style() -> str:
    return f'''
    .eye {{ fill: {DIM}; font-family: {MONO}; font-size: 12px; letter-spacing: 2.4px; }}
    .name {{ fill: {INK}; font-family: {SERIF}; font-size: 32px; }}
    .sentence {{ fill: {MUTED}; font-family: {SANS}; font-size: 15px; }}
    .result {{ fill: {INK}; font-family: {SERIF}; font-size: 18px; }}
    .stat {{ fill: {INK}; font-family: {SERIF}; font-size: 28px; }}
    .title {{ fill: {INK}; font-family: {SERIF}; font-size: 22px; }}
    .note {{ fill: {MUTED}; font-family: {MONO}; font-size: 12px; }}
    .sandnote {{ fill: {SAND}; font-family: {SERIF}; font-size: 16px; }}
    .label {{ fill: {DIM}; font-family: {MONO}; font-size: 12px; letter-spacing: 1.1px; }}
    .index {{ fill: {DIM}; font-family: {MONO}; font-size: 12px; letter-spacing: 1.6px; }}
    .steel {{ fill: none; stroke: {STEEL}; stroke-width: 1.2; stroke-linejoin: round; }}
    .member {{ fill: none; stroke: {MEMBER}; stroke-width: 1.8; stroke-linejoin: round; }}
    .ridge {{ fill: none; stroke: {HOT}; stroke-width: 1.7; stroke-linecap: round; stroke-dasharray: 18 280; animation: glide 5.2s linear infinite; }}
    .bead {{ fill: {HOT_SOFT}; }}
    .halo {{ fill: {HOT}; opacity: 0.28; }}
    .live {{ fill: {HOT}; animation: blink 2.8s ease-in-out infinite; }}
    .scan {{ fill: {HOT_SOFT}; opacity: 0.20; }}
    .sandline {{ fill: none; stroke: {SAND}; stroke-width: 1.4; stroke-linecap: round; }}
    .sandmove {{ fill: none; stroke: {SAND}; stroke-width: 1.6; stroke-linecap: round; stroke-dasharray: 10 90; animation: glide 7s linear infinite; }}
    @keyframes glide {{ to {{ stroke-dashoffset: -220; }} }}
    @keyframes blink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .ridge, .live, .scan, .sandmove {{ animation: none; }}
      .mover {{ display: none; }}
    }}'''


def chrome(width: int, height: int) -> str:
    return f'''
    <g clip-path="url(#board)">
    <rect width="{width}" height="{height}" fill="{PAPER}"/>
    <rect width="{width}" height="{height}" fill="url(#grid)"/>
    <path d="M28 28 H72 M28 28 V72 M{width - 28} 28 H{width - 72} M{width - 28} 28 V72 M28 {height - 28} H72 M28 {height - 28} V{height - 72} M{width - 28} {height - 28} H{width - 72} M{width - 28} {height - 28} V{height - 72}" fill="none" stroke="#314458" stroke-width="1"/>'''


def defs(width: int, height: int) -> str:
    return f'''<defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0 H0 V24" fill="none" stroke="#121a26" stroke-width="1"/>
    </pattern>
    <clipPath id="board"><rect width="{width}" height="{height}" rx="22"/></clipPath>
  </defs>'''


def map_pts(pts, ox, oy, scale):
    return [(ox + x * scale, oy - y * scale) for x, y in pts]


def plate_paths(ox, oy, scale, outline_id: str) -> str:
    parts = []
    outline = map_pts(OUTLINE, ox, oy, scale)
    for feature in (SLOT, *WINDOWS, *TRIS):
        parts.append(f'<path d="{poly(map_pts(feature, ox, oy, scale))}" class="steel"/>')
    d = poly(outline)
    parts.append(f'<path id="{outline_id}" d="{d}" class="member"/>')
    parts.append(f'<path d="{d}" class="ridge"/>')
    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    block(min(xs), min(ys), max(xs), max(ys), "plate")
    return "\n      ".join(parts)


def hero() -> str:
    reset_layout()
    width, height = 1200, 500
    drawing = plate_paths(640, 418, 1.95, "plate")
    left = "\n      ".join(
        [
            text(48, 128, "chassis-plate-cnc", "name", 32, "serif"),
            text(48, 178, "A 160 by 130 mm acrylic plate,", "sentence", 15, "sans"),
            text(48, 200, "cut on tool-centre paths.", "sentence", 15, "sans"),
            text(48, 264, "Four corners, 15 mm each.", "result", 18, "serif"),
            text(48, 300, "Two passes, down to Z-4.2.", "result", 18, "serif"),
            text(48, 336, "Finished face gouged: 0 mm2.", "result", 18, "serif"),
        ]
    )
    labels = "\n      ".join(
        [
            text(796, 142, "160 mm", "label", 12, "mono", anchor="middle"),
            text(968, 286, "130 mm", "label", 12, "mono"),
        ]
    )
    assert_clear("hero")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {width} {height}" role="img">
  <title>chassis-plate-cnc. A 160 by 130 mm acrylic plate. Two passes down to Z-4.2. Finished face gouged: 0 mm2.</title>
  <desc>The outline has four 15 mm corner cuts. The program uses tool-centre paths. A height-map check of the program finds 0 mm2 gouged on the finished face.</desc>
  {defs(width, height)}
  <style>{style()}</style>
  {chrome(width, height)}
    <circle class="live" cx="48" cy="68" r="3.4"/>
    <text class="eye" x="62" y="72">PLATE</text>
    {left}
    <g>
      <rect x="548" y="24" width="620" height="452" rx="16" fill="{PANEL}"/>
      <rect class="scan mover" x="548" y="40" width="620" height="1.4">
        <animate attributeName="y" values="40;460;40" dur="9s" repeatCount="indefinite"/>
      </rect>
      <text class="eye" x="572" y="56">OUTLINE</text>
      {drawing}
      <circle class="halo mover" r="7">
        <animateMotion dur="8s" repeatCount="indefinite">
          <mpath href="#plate" xlink:href="#plate"/>
        </animateMotion>
      </circle>
      <circle class="bead mover" r="3.1">
        <animateMotion dur="8s" repeatCount="indefinite">
          <mpath href="#plate" xlink:href="#plate"/>
        </animateMotion>
      </circle>
      {labels}
    </g>
  </g>
  <rect x="548.5" y="24.5" width="619" height="451" rx="16" fill="none" stroke="{LINE}"/>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="22" fill="none" stroke="{LINE}"/>
</svg>
'''


def mini_plate() -> str:
    return plate_paths(48, 300, 0.95, "mini")


def cutters() -> str:
    block(48, 176, 96, 224, "d3")
    block(150, 168, 230, 248, "d6")
    return "\n      ".join(
        [
            '<circle cx="72" cy="200" r="22" fill="none" stroke="#7f93a3" stroke-width="1.4"/>',
            '<circle cx="190" cy="208" r="44" fill="none" stroke="#c5d0d8" stroke-width="1.6"/>',
            text(72, 168, "3 mm", "label", 12, "mono", anchor="middle"),
            text(190, 156, "6 mm", "label", 12, "mono", anchor="middle"),
            '<circle class="bead mover" r="3">'
            '<animate attributeName="cx" values="72;72;190;190;72" keyTimes="0;0.35;0.5;0.85;1" dur="6s" repeatCount="indefinite"/>'
            '<animate attributeName="cy" values="200;200;208;208;200" keyTimes="0;0.35;0.5;0.85;1" dur="6s" repeatCount="indefinite"/>'
            "</circle>",
        ]
    )


def depth_mark() -> str:
    block(78, 168, 86, 258, "depth")
    return "\n      ".join(
        [
            '<path d="M82 168 V258" class="steel"/>',
            text(96, 176, "Z0", "label", 12, "mono"),
            text(96, 262, "Z-4.2", "label", 12, "mono"),
            '<circle class="bead mover" r="3" cx="82">'
            '<animate attributeName="cy" values="168;168;258;258;168" keyTimes="0;0.2;0.55;0.8;1" dur="5s" repeatCount="indefinite"/>'
            "</circle>",
        ]
    )


def checks() -> str:
    return "\n      ".join(
        [
            text(18, 188, "gouge  0.000 mm2", "note", 12, "mono"),
            text(18, 216, "through  0.000 mm2", "note", 12, "mono"),
            text(18, 244, "scrap  0.000 mm2", "note", 12, "mono"),
            '<circle class="bead mover" r="3" cx="214">'
            '<animate attributeName="cy" values="184;184;212;212;240;240;184" keyTimes="0;0.22;0.32;0.52;0.62;0.88;1" dur="6s" repeatCount="indefinite"/>'
            "</circle>",
        ]
    )


def card(i: int, index: str, title: str, stat: str, sub: str, diagram: str, notes: list[tuple[str, str]]) -> str:
    x = 20 + i * 294
    head = "\n      ".join(
        [
            text(18, 36, index, "index", 12, "mono"),
            text(18, 72, title, "title", 22, "serif"),
            text(18, 114, stat, "stat", 28, "serif"),
            text(18, 140, sub, "note", 12, "mono"),
        ]
    )
    body = "\n      ".join(
        text(
            18,
            328 + 28 * k,
            line,
            kind,
            16 if kind == "sandnote" else 12,
            "serif" if kind == "sandnote" else "mono",
            fill=SAND if kind == "sandnote" else None,
        )
        for k, (kind, line) in enumerate(notes)
    )
    block(262, 20, 290, 440, "card edge")
    assert_clear(title)
    return f'''<g transform="translate({x} 56)">
      <rect width="278" height="448" rx="18" fill="{PANEL}" stroke="{LINE}"/>
      {head}
      {diagram}
      {body}
    </g>'''


def pieces() -> str:
    reset_layout()
    width, height = 1200, 528
    cards = "\n    ".join(
        [
            card(0, "01", "Plate", "160 x 130", "mm, finished", mini_plate(), [
                ("note", "corners 15 mm"),
                ("note", "sheet 4 mm"),
                ("sandnote", "drawn chamfers, label R5"),
            ]),
            card(1, "02", "Cutters", "8000 rpm", "both tools", cutters(), [
                ("note", "3 mm at 350 mm/min"),
                ("note", "6 mm at 600 mm/min"),
                ("sandnote", "starting feeds"),
            ]),
            card(2, "03", "Depth", "Z-4.2", "two passes", depth_mark(), [
                ("note", "2.1 mm a pass"),
                ("note", "about 7.5 min"),
                ("sandnote", "0.2 mm into the board"),
            ]),
            card(3, "04", "Height map", "0 mm2", "gouged on the face", checks(), [
                ("note", "corners 18.15 mm2"),
                ("note", "theory 17.61 mm2"),
                ("sandnote", "0.538 mm2 beyond the cutter"),
            ]),
        ]
    )
    play = (
        '<circle class="mover" r="3.2" cy="48" fill="#9fd8dc">'
        '<animate attributeName="cx" dur="16s" repeatCount="indefinite" '
        'values="159;159;453;453;747;747;1041;1041;159" '
        'keyTimes="0;0.20;0.26;0.45;0.51;0.70;0.76;0.95;1"/>'
        "</circle>"
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {width} {height}" role="img">
  <title>Four pieces. Plate 160 by 130 mm. Both cutters at 8000 rpm. Depth Z-4.2. Finished face gouged 0 mm2.</title>
  <desc>Corner leftovers are 18.15 mm2 against a round-cutter theory of 17.61 mm2. A further 0.538 mm2 is beyond the 3 mm cutter. Cutting time is about 7.5 min.</desc>
  {defs(width, height)}
  <style>{style()}</style>
  {chrome(width, height)}
    <circle class="live" cx="36" cy="36" r="3.2"/>
    <text class="eye" x="48" y="40">FOUR PIECES</text>
    {play}
    {cards}
  </g>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="22" fill="none" stroke="{LINE}"/>
</svg>
'''


def limits() -> str:
    reset_layout()
    width, height = 1200, 420
    lines = [
        "The corner label says R5. The cut is a 15 mm chamfer.",
        "Thickness is assumed 4 mm. The drawing allows 3 to 5.",
        "Feeds are starting values. Prove them on scrap.",
        "0.538 mm2 is left beyond the 3 mm round cutter.",
        "The check is a height map, not a cut on a machine.",
        "Every number in the program carries a decimal point.",
    ]
    left = "\n      ".join(text(56, 118 + 38 * i, line, "sandnote", 16, "serif") for i, line in enumerate(lines))
    checks = [
        ("01", "generate_chassis_plate.py", "writes the program"),
        ("02", "simulate_nc.py", "0.05 mm height map"),
        ("03", "dry run", "20 mm up, then single block"),
    ]
    right = "\n      ".join(
        text(800, 130 + 70 * i, f"{index}  {name}", "note", 12, "mono")
        + text(800, 152 + 70 * i, job, "label", 12, "mono")
        for i, (index, name, job) in enumerate(checks)
    )
    assert_clear("limits")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">
  <title>Limits. The corners are 15 mm chamfers. Thickness is assumed 4 mm. The check is a height map.</title>
  <desc>The drawing label says R5. Feeds are starting values. 0.538 mm2 is left beyond the 3 mm round cutter. This is not a cut on a machine.</desc>
  {defs(width, height)}
  <style>{style()}</style>
  {chrome(width, height)}
    <circle class="live" cx="36" cy="36" r="3.2"/>
    <text class="eye" x="48" y="40">LIMITS</text>
    <text class="eye" x="780" y="64">RUN</text>
    <rect x="28" y="80" width="720" height="312" rx="18" fill="{PANEL}" stroke="{LINE}"/>
    <rect x="768" y="80" width="404" height="312" rx="18" fill="{PANEL}" stroke="{LINE}"/>
    <path class="sandline" d="M40 108 V364"/>
    <path class="sandmove mover" d="M40 108 V364"/>
    {left}
    {right}
    <circle class="mover" r="3.2" cx="784" fill="#9fd8dc">
      <animate attributeName="cy" dur="9s" repeatCount="indefinite"
        values="126;126;196;196;266;266;126"
        keyTimes="0;0.24;0.34;0.58;0.68;0.92;1"/>
    </circle>
  </g>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="22" fill="none" stroke="{LINE}"/>
</svg>
'''


def reject(name: str, svg: str) -> None:
    if "\u2014" in svg:
        raise SystemExit(f"{name} contains an em dash")
    lowered = svg.lower()
    for word in HYPE:
        if word in lowered:
            raise SystemExit(f"{name} contains {word}")
    try:
        ET.fromstring(svg)
    except ET.ParseError as exc:
        raise SystemExit(f"{name} is not XML: {exc}") from exc


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    boards = {"hero.svg": hero(), "pieces.svg": pieces(), "limits.svg": limits()}
    joined = "\n".join(boards.values())
    missing = [item for item in LOCKED if item not in joined]
    if missing:
        raise SystemExit("missing locked strings: " + ", ".join(missing))
    for name, svg in boards.items():
        reject(name, svg)
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
    print("wrote", ", ".join(boards))


if __name__ == "__main__":
    main()
