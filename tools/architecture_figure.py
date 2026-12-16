"""Draw the BEACON architecture figure as vector SVG and export it for print.

The figure is the project architecture shown on the home page: the grid-outage cascade, the
three phases, the two parallel work packages and the certified guarantee. It is drawn as SVG
so it stays sharp at any zoom, and exported to PNG at 600 dpi and to vector PDF.

    python tools/architecture_figure.py            # writes beacon/static/img/beacon-architecture.svg
    python tools/architecture_figure.py --export   # also writes the 600 dpi PNG and the PDF (needs Playwright)
"""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "beacon" / "static" / "img"
W, H = 1473, 832
FONT = "'Times New Roman', 'Liberation Serif', Times, serif"
_FONTS = {}


def font(size: float, bold: bool = False):
    key = (round(size * 4), bold)
    if key not in _FONTS:
        name = "LiberationSerif-Bold.ttf" if bold else "LiberationSerif-Regular.ttf"
        _FONTS[key] = ImageFont.truetype(f"/usr/share/fonts/truetype/liberation/{name}", size=int(size * 4))
    return _FONTS[key]


def width(text: str, size: float, bold: bool = False) -> float:
    return font(size, bold).getlength(text) / 4


def wrap(text: str, size: float, max_w: float, bold: bool = False) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if width(trial, size, bold) <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + ([line] if line else [])


# ---------------------------------------------------------------- palette
C = {
    "ink": "#121417", "body": "#22252B",
    "risk_bg": "#F4C4C4", "risk_line": "#AE4A4E", "risk_card": "#F8DCDB", "chev": "#C4666A", "red_arrow": "#C2575C",
    "p1_bg": "#DCE7FA", "p1_line": "#4E73A6", "p1_card": "#E5EEFD",
    "mid_bg": "#C6DCB5", "mid_line": "#5F7F4B", "mid_sub": "#E1EFD7", "mid_card": "#DCEAD2", "pill": "#E7F0DB", "pill_line": "#9DB889",
    "slate": "#5B6B82",
    "p3_bg": "#FBD8C0", "p3_line": "#C9773D", "p3_card": "#FCEADA",
    "gold_bg": "#D7AC42", "gold_line": "#A27718", "gold_card": "#FCEDC4", "gold_card_line": "#CFA236",
    "amber": "#F2B92B", "yellow": "#F6C744", "grey": "#6F757E", "grey2": "#9AA1AA",
    "blue": "#3F79C8", "blue2": "#8DB4E6", "green": "#3E8E4E", "green2": "#8CC79A", "orange": "#E58E3A", "red": "#D64545",
}
S = f'stroke="{C["ink"]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'


def rect(x, y, w, h, fill, stroke, r=12, sw=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def text(x, y, s, size, bold=False, anchor="start", italic=False, fill=None):
    weight = ' font-weight="700"' if bold else ""
    style = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{weight}{style} text-anchor="{anchor}" '
            f'fill="{fill or C["ink"]}">{escape(s)}</text>')


def card(x, y, w, h, fill, line, icon, title, body, icon_w=82, title_size=18.5, body_size=16.5):
    """Card with an icon on the left, a bold title and wrapped body text, centred vertically.

    Type starts at the original figure's size and steps down only if the text would not fit."""
    tx = x + icon_w + 8
    max_w = w - (tx - x) - 12
    while True:
        t_lines = wrap(title, title_size, max_w, bold=True)
        b_lines = wrap(body, body_size, max_w)
        th, bh = title_size * 1.12, body_size * 1.3
        block = len(t_lines) * th + 4 + len(b_lines) * bh
        if block <= h - 14 or body_size <= 13:
            break
        title_size -= 0.5
        body_size -= 0.5
    y0 = y + (h - block) / 2 + title_size * 0.86
    out = [rect(x, y, w, h, fill, line, r=11)]
    out.append(icon(x + 8 + (icon_w - 8) / 2, y + h / 2))
    for i, s in enumerate(t_lines):
        out.append(text(tx, y0 + i * th, s, title_size, bold=True))
    by = y0 + len(t_lines) * th + 4 + body_size * 0.06
    for i, s in enumerate(b_lines):
        out.append(text(tx, by + i * bh, s, body_size, fill=C["body"]))
    return "".join(out)


# ---------------------------------------------------------------- icons (centred on cx, cy, about 64 px)
def g(cx, cy, inner, scale=1.0):
    return f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale})">{inner}</g>'


def icon_storm(cx, cy):
    return g(cx, cy, f'''
<path d="M-26,4 a14,14 0 0 1 4,-27 a19,19 0 0 1 36,-4 a13,13 0 0 1 12,25 z" fill="{C["grey"]}" {S}/>
<path d="M-2,4 l-8,16 h9 l-6,15 l17,-20 h-9 l6,-11 z" fill="{C["yellow"]}" {S}/>
<path d="M-22,12 q-3,5 0,8 q3,-3 0,-8 M-16,24 q-3,5 0,8 q3,-3 0,-8 M18,12 q-3,5 0,8 q3,-3 0,-8 M24,24 q-3,5 0,8 q3,-3 0,-8" fill="none" stroke="{C["blue"]}" stroke-width="2" stroke-linecap="round"/>''')


def icon_tower_plug(cx, cy):
    return g(cx, cy, f'''
<path d="M-14,30 L-4,-14 L6,30 M-11,18 L3,18 M-8,4 L0,4 M-12,24 L3,10 M-9,10 L2,24 M-6,-2 L1,-2" fill="none" {S}/>
<circle cx="-4" cy="-17" r="3.5" fill="{C["red"]}" stroke="{C["ink"]}" stroke-width="1.5"/>
<path d="M-14,-24 a14,14 0 0 0 0,15 M-19,-28 a20,20 0 0 0 0,23 M6,-24 a14,14 0 0 1 0,15 M11,-28 a20,20 0 0 1 0,23" fill="none" {S}/>
<path d="M6,30 C14,36 20,30 22,20 L22,10" fill="none" {S}/>
<rect x="15" y="-6" width="15" height="16" rx="3" fill="{C["grey"]}" {S}/>
<path d="M19,-6 v-7 M26,-6 v-7" {S}/>''')


def icon_battery_low(cx, cy):
    return g(cx, cy, f'''
<rect x="-30" y="-18" width="42" height="28" rx="4" fill="#fff" {S}/>
<rect x="12" y="-10" width="5" height="12" rx="1.5" fill="{C["ink"]}"/>
<rect x="-26" y="-14" width="9" height="20" rx="2" fill="{C["red"]}"/>
<path d="M-6,-14 l-7,12 h8 l-4,10 l12,-14 h-8 l4,-8 z" fill="{C["yellow"]}" {S}/>
<circle cx="18" cy="16" r="11" fill="{C["amber"]}" {S}/>
<path d="M18,10 v6 l4,3" fill="none" {S}/>''')


def icon_phone_blackout(cx, cy):
    return g(cx, cy, f'''
<rect x="-20" y="-28" width="28" height="54" rx="5" fill="#fff" {S}/>
<path d="M-11,-8 l10,10 M-1,-8 l-10,10" fill="none" stroke="{C["ink"]}" stroke-width="2.6" stroke-linecap="round"/>
<path d="M-12,20 h12" {S}/>
<path d="M-30,-8 a12,12 0 0 0 0,16 M-35,-12 a18,18 0 0 0 0,24" fill="none" {S}/>
<path d="M10,-2 q10,-9 22,0 l-2,6 l-5,-1 l-1,-3 q-6,-2 -6,0 l-1,3 l-5,1 z" fill="{C["red"]}" {S}/>
<rect x="12" y="4" width="18" height="12" rx="3" fill="{C["red"]}" {S}/>
<circle cx="21" cy="10" r="3" fill="#fff" stroke="{C["ink"]}" stroke-width="1.4"/>''')


def icon_city(cx, cy):
    return g(cx, cy, f'''
<path d="M-38,22 L0,40 L38,22 L0,4 z" fill="{C["blue2"]}" {S}/>
<path d="M-24,22 v-34 l10,-5 l10,5 v34 z" fill="{C["blue"]}" {S}/>
<path d="M-4,26 v-46 l11,-6 l11,6 v46 z" fill="#5B8FD6" {S}/>
<path d="M18,24 v-22 l9,-4 l9,4 v22 z" fill="{C["blue"]}" {S}/>
<path d="M-20,-6 h4 M-20,2 h4 M-20,10 h4 M1,-14 h5 M1,-6 h5 M1,2 h5 M1,10 h5 M22,6 h4 M22,14 h4" stroke="#fff" stroke-width="2"/>
<rect x="-40" y="-38" width="22" height="16" rx="2" fill="#fff" {S}/>
<path d="M-36,-26 l5,-5 l4,3 l6,-6" fill="none" stroke="{C["blue"]}" stroke-width="2"/>''')


def icon_databases(cx, cy):
    def cyl(x, y, colour):
        return (f'<path d="M{x-9},{y-5} v10 a9,4 0 0 0 18,0 v-10" fill="{colour}" {S}/>'
                f'<ellipse cx="{x}" cy="{y-5}" rx="9" ry="4" fill="{colour}" {S}/>')
    return g(cx, cy, cyl(0, -18, C["grey2"]) + cyl(-24, 0, C["blue2"]) + cyl(24, 0, C["green2"]) + cyl(0, 20, C["orange"]) +
             f'<path d="M-12,0 h-2 M12,0 h2 M0,-8 v3 M0,8 v4" {S}/><circle cx="0" cy="0" r="3.5" fill="{C["ink"]}"/>'
             f'<path d="M-6,0 l-4,-3 v6 z M6,0 l4,-3 v6 z" fill="{C["ink"]}"/>')


def icon_graph(cx, cy):
    nodes = [(-24, -16, C["blue"]), (-26, 16, C["orange"]), (0, -26, C["green"]), (0, 0, C["green2"]), (2, 26, C["blue2"]), (26, -12, C["red"]), (24, 16, C["amber"])]
    edges = [(0, 3), (1, 3), (2, 3), (3, 4), (3, 5), (3, 6), (0, 2), (5, 6), (1, 4)]
    e = "".join(f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{C["ink"]}" stroke-width="1.6"/>' for a, b in edges)
    n = "".join(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{c}" stroke="{C["ink"]}" stroke-width="1.8"/>' for x, y, c in nodes)
    return g(cx, cy, e + n)


def icon_gauge(cx, cy):
    return g(cx, cy - 6, f'''
<path d="M-28,8 A28,28 0 0 1 -14,-16" fill="none" stroke="#4CAF50" stroke-width="9"/>
<path d="M-12,-17 A28,28 0 0 1 12,-17" fill="none" stroke="{C["amber"]}" stroke-width="9"/>
<path d="M14,-16 A28,28 0 0 1 28,8" fill="none" stroke="{C["red"]}" stroke-width="9"/>
<path d="M-33,8 A33,33 0 0 1 33,8" fill="none" stroke="{C["ink"]}" stroke-width="1.6"/>
<path d="M0,8 L17,-12" stroke="{C["ink"]}" stroke-width="3" stroke-linecap="round"/>
<circle cx="0" cy="8" r="4.5" fill="{C["ink"]}"/>
<text x="0" y="31" font-size="12.5" text-anchor="middle" fill="{C["ink"]}">Risk level</text>''')


def icon_chip(cx, cy, arrows=False):
    pins = "".join(f'<path d="M{p},-26 v-6 M{p},26 v6 M-26,{p} h-6 M26,{p} h6" {S}/>' for p in (-14, -4, 6, 16))
    inner = (f'<path d="M-9,-3 h18 M-4,-9 l-6,6 l6,6 M4,3 h-18" fill="none" stroke="{C["ink"]}" stroke-width="2"/>'
             f'<path d="M9,3 l-6,6 M9,3 l-6,-6" fill="none" stroke="{C["ink"]}" stroke-width="2"/>' if arrows else
             f'<rect x="-10" y="-10" width="20" height="20" rx="2" fill="{C["green"]}" {S}/>')
    return g(cx, cy, f'<rect x="-26" y="-26" width="52" height="52" rx="7" fill="{C["green2"]}" {S}/>'
                     f'<rect x="-18" y="-18" width="36" height="36" rx="4" fill="#E9F4E2" {S}/>' + pins + inner)


def icon_neural(cx, cy):
    layers = [[-18, 0, 18], [-26, -9, 9, 26], [-12, 12]]
    xs = [-26, 0, 26]
    colours = [C["blue"], C["orange"], C["green"]]
    e = ""
    for li in range(2):
        for y1 in layers[li]:
            for y2 in layers[li + 1]:
                e += f'<line x1="{xs[li]}" y1="{y1}" x2="{xs[li + 1]}" y2="{y2}" stroke="{C["ink"]}" stroke-width="1.2" opacity="0.8"/>'
    n = "".join(f'<circle cx="{xs[li]}" cy="{y}" r="6" fill="{colours[li]}" stroke="{C["ink"]}" stroke-width="1.7"/>' for li in range(3) for y in layers[li])
    return g(cx, cy, e + n)


def icon_shield(cx, cy):
    return g(cx, cy, f'''
<path d="M0,-30 L24,-20 V0 C24,16 12,26 0,32 C-12,26 -24,16 -24,0 V-20 z" fill="{C["green2"]}" {S}/>
<path d="M0,-22 L17,-15 V0 C17,11 9,19 0,24 C-9,19 -17,11 -17,0 V-15 z" fill="{C["green"]}" stroke="{C["ink"]}" stroke-width="1.4"/>
<path d="M-9,1 l6,7 l13,-14" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>''')


def icon_energy(cx, cy):
    return g(cx, cy, f'''
<rect x="-30" y="-28" width="16" height="24" rx="3" fill="{C["green2"]}" {S}/><rect x="-25" y="-31" width="6" height="3" fill="{C["ink"]}"/>
<path d="M-22,-24 l-4,8 h5 l-3,7 l8,-10 h-5 l3,-5 z" fill="{C["yellow"]}" stroke="{C["ink"]}" stroke-width="1.2"/>
<rect x="6" y="-30" width="14" height="24" rx="2" fill="{C["blue2"]}" {S}/>
<path d="M20,-24 h5 v12 a3,3 0 0 0 6,0 v-10 l-4,-4" fill="none" {S}/>
<text x="13" y="-13" font-size="10" font-weight="700" text-anchor="middle" fill="{C["ink"]}">H₂</text>
<path d="M-8,-2 l-8,14 h8 l-4,12 l14,-16 h-8 l5,-10 z" fill="{C["yellow"]}" {S}/>
<path d="M-32,6 l18,0 l-4,22 l-18,0 z" fill="{C["green"]}" {S}/>
<path d="M4,10 l28,-4 l4,20 l-28,4 z" fill="{C["blue"]}" {S}/>
<path d="M18,8 l2,20 M6,18 l28,-4" stroke="#fff" stroke-width="1.5"/>''')


def icon_handshake(cx, cy):
    return g(cx, cy + 4, f'''
<path d="M-34,6 l14,-12 l12,6 l8,-4 l10,4 l10,-2 l14,12 l-14,14 l-6,-4 l-8,6 l-6,-4 l-6,4 l-8,-6 l-6,4 z" fill="{C["amber"]}" {S}/>
<path d="M-34,6 l-6,-6 l10,-12 l10,6 M34,6 l6,-6 l-10,-12 l-10,6" fill="{C["blue2"]}" {S}/>
<path d="M-8,0 l8,8 M0,0 l8,8 M8,0 l6,6" fill="none" stroke="{C["ink"]}" stroke-width="1.6"/>
<path d="M0,-38 L11,-33 V-24 C11,-17 5,-13 0,-10 C-5,-13 -11,-17 -11,-24 V-33 z" fill="{C["green"]}" {S}/>
<path d="M-4,-25 l3,3 l6,-7" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>
<path d="M-24,-28 a16,16 0 0 1 10,-8 M24,-28 a16,16 0 0 0 -10,-8" fill="none" stroke="{C["ink"]}" stroke-width="1.6" marker-end="url(#ah)"/>''')


def icon_testbed(cx, cy):
    return g(cx, cy, f'''
<rect x="-38" y="-30" width="34" height="24" rx="2" fill="#fff" {S}/><path d="M-34,-12 l6,-7 l5,4 l7,-9 l8,6" fill="none" stroke="{C["blue"]}" stroke-width="2"/>
<rect x="4" y="-36" width="34" height="26" rx="2" fill="#fff" {S}/><path d="M9,-28 h24 M9,-22 h16 M9,-16 h20" stroke="{C["grey2"]}" stroke-width="2"/>
<path d="M-42,4 h84 M-36,4 v26 M36,4 v26" fill="none" {S}/>
<rect x="-26" y="-6" width="52" height="10" rx="2" fill="{C["grey2"]}" {S}/>
<rect x="-30" y="10" width="14" height="18" rx="2" fill="{C["green2"]}" {S}/><rect x="16" y="10" width="14" height="18" rx="2" fill="{C["green2"]}" {S}/>
<path d="M-6,12 v14 h12 v-14 z" fill="{C["amber"]}" {S}/>''')


def icon_monitor_storm(cx, cy):
    return g(cx, cy, f'''
<rect x="-34" y="-26" width="68" height="44" rx="4" fill="#E8F0FA" {S}/>
<path d="M-6,18 l-4,12 h20 l-4,-12" fill="{C["grey2"]}" {S}/>
<path d="M-24,-2 a8,8 0 0 1 3,-15 a11,11 0 0 1 20,-2 a7,7 0 0 1 7,13 z" fill="{C["grey"]}" stroke="{C["ink"]}" stroke-width="1.6"/>
<path d="M-12,-2 l-4,8 h5 l-3,7 l8,-10 h-5 l3,-5 z" fill="{C["yellow"]}" stroke="{C["ink"]}" stroke-width="1.2"/>
<path d="M8,4 l8,-10 l8,6 l6,-4 v14 h-22 z" fill="{C["green2"]}" stroke="{C["ink"]}" stroke-width="1.4"/>
<path d="M12,-14 q6,-4 12,0 M10,-19 q8,-6 16,0" fill="none" stroke="{C["blue"]}" stroke-width="1.6"/>''')


def icon_5g(cx, cy):
    rows = "".join(f'<rect x="-34" y="{y}" width="26" height="12" rx="2" fill="#fff" {S}/><circle cx="-14" cy="{y + 6}" r="2" fill="{C["green"]}"/>' for y in (-32, -16, 0, 16))
    return g(cx, cy, rows + f'''
<text x="16" y="-4" font-size="22" font-weight="700" text-anchor="middle" fill="{C["ink"]}">5G</text>
<rect x="-2" y="6" width="36" height="22" rx="2" fill="{C["blue2"]}" {S}/>
<path d="M2,18 h6 v-6 h6 v10 h6 v-14 h6 v8 h4" fill="none" stroke="{C["ink"]}" stroke-width="1.6"/>''')


def icon_toolkit(cx, cy):
    return g(cx, cy, f'''
<rect x="-36" y="-30" width="52" height="44" rx="3" fill="#fff" {S}/>
<path d="M-36,-20 h52" {S}/><circle cx="-31" cy="-25" r="1.6" fill="{C["red"]}"/><circle cx="-26" cy="-25" r="1.6" fill="{C["amber"]}"/>
<rect x="-31" y="-15" width="14" height="24" fill="{C["blue2"]}" stroke="{C["ink"]}" stroke-width="1.4"/>
<path d="M-13,-12 h22 M-13,-6 h18 M-13,0 h22" stroke="{C["orange"]}" stroke-width="3"/>
<path d="M2,2 h24 l8,8 v24 h-32 z" fill="#fff" {S}/><path d="M26,2 v8 h8" fill="none" {S}/>
<path d="M8,16 h20 M8,22 h20 M8,28 h14" stroke="{C["grey"]}" stroke-width="1.8"/>''')


def icon_check(cx, cy):
    return g(cx, cy, f'''
<circle cx="0" cy="0" r="20" fill="{C["green"]}" stroke="{C["ink"]}" stroke-width="2.2"/>
<path d="M-9,0 l6,7 l12,-13" fill="none" stroke="{C["ink"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>''')


def icon_pylon(cx, cy):
    return g(cx, cy, f'''
<path d="M-18,26 L-4,-26 L10,26 M-12,4 h20 M-9,-8 h14 M-22,-12 h36 M-16,-20 h24 M-14,16 l18,-12 M-10,4 l14,12 M-8,-8 l10,10" fill="none" {S}/>
<path d="M-22,-12 v4 M14,-12 v4 M-16,-20 v4 M8,-20 v4" {S}/>
<path d="M24,22 v-36 M18,-8 l6,-8 l6,8" fill="none" stroke="{C["amber"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>''')


# ---------------------------------------------------------------- arrows
def down_arrow(cx, y):
    return f'<path d="M{cx - 9},{y} h18 v12 h9 l-18,15 l-18,-15 h9 z" fill="{C["red_arrow"]}"/>'


def right_arrow(x, cy):
    return f'<path d="M{x},{cy - 9} h12 v-9 l16,18 l-16,18 v-9 h-12 z" fill="{C["slate"]}"/>'


def chevron(cx, cy):
    return f'<path d="M{cx - 7},{cy - 13} l7,0 l9,13 l-9,13 l-7,0 l9,-13 z" fill="{C["chev"]}"/>'


# ---------------------------------------------------------------- figure
def part(pid: str, *content: str) -> str:
    """A named part of the figure; the animated walkthrough highlights parts by id."""
    return f'<g id="{pid}" class="part">' + "".join(content) + "</g>"


def build_svg() -> str:
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" role="img" '
         f'aria-label="BEACON project architecture: outage-resilient emergency 999 coverage">',
         '<defs><marker id="ah" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#121417"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         part("title", text(W / 2, 36, "BEACON Project Architecture: Outage-Resilient Emergency 999 Coverage", 30, bold=True, anchor="middle"))]
    # risk context band
    o.append(part("risk-panel", rect(6, 57, W - 12, 152, C["risk_bg"], C["risk_line"], r=16),
                  text(W / 2, 89, "RISK CONTEXT: GRID OUTAGE CASCADE", 19.5, bold=True, anchor="middle")))
    risk = [
        (icon_storm, "Power Grid Outage", "Severe weather or failure cuts mains electricity supply."),
        (icon_tower_plug, "Mast Mains Loss", "Base stations switch immediately to backup battery reserves."),
        (icon_battery_low, "Rapid Battery Depletion", "About 80% of UK sites hold under 1 h of backup power."),
        (icon_phone_blackout, "999 Access Blackout", "Public loses critical emergency roaming network availability."),
    ]
    xs = [19, 387, 754, 1122]
    for i, ((ic, t, b), x) in enumerate(zip(risk, xs), 1):
        o.append(part(f"risk-{i}", card(x, 104, 333, 94, C["risk_card"], C["risk_line"], ic, t, b, icon_w=86)))
    for i, cx in enumerate((369, 737, 1104), 1):
        o.append(part(f"chev-{i}", chevron(cx, 151)))
    for i, cx in enumerate((186, 737, 1290), 1):
        o.append(part(f"down-{i}", down_arrow(cx, 213)))
    # phase 1
    o.append(part("p1-panel", rect(6, 242, 361, 488, C["p1_bg"], C["p1_line"], r=16), g(58, 290, icon_city(0, 0), scale=0.9),
                  text(226, 275, "PHASE 1: OUTAGE-", 19.5, bold=True, anchor="middle"),
                  text(226, 301, "RISK TWIN & EaR", 19.5, bold=True, anchor="middle"),
                  text(214, 332, "(WP1: M1-12)", 18, anchor="middle")))
    p1 = [(icon_databases, "Multi-Source Data Fusion", "Combines DNO outage logs, weather, and mast feeds."),
          (icon_graph, "Correlated Outage Modelling", "Applies Bayesian survival models to predict spatial power cuts."),
          (icon_gauge, "EaR Metric Quantified", "Computes Emergency-Access-at-Risk using Monte Carlo simulation.")]
    for pid, (ic, t, b), y in zip(("p1-data", "p1-model", "p1-ear"), p1, (345, 477, 608)):
        o.append(part(pid, card(20, y, 332, 118 if y < 600 else 110, C["p1_card"], C["p1_line"], ic, t, b, icon_w=88)))
    o.append(part("arrow-1", right_arrow(370, 487)))
    # parallel technical solutions
    o.append(part("mid-panel", rect(403, 242, 669, 463, C["mid_bg"], C["mid_line"], r=16), icon_chip(466, 284),
                  icon_chip(1007, 284, arrows=True),
                  f'<text x="737" y="274" font-size="18.5" text-anchor="middle" fill="{C["ink"]}">'
                  f'<tspan font-weight="700">PARALLEL TECHNICAL SOLUTIONS</tspan> (M7-30)</text>',
                  rect(549, 288, 376, 27, C["pill"], C["pill_line"], r=13.5, sw=1.5),
                  text(737, 307, "EQUAL WEIGHT & PARALLEL EXECUTION", 15, bold=True, anchor="middle")))
    for pid, x, wp, sub in (("wp2-panel", 413, "WP2", "Certified outage-mode AI control"), ("wp3-panel", 745, "WP3", "Multi-operator multi-vector backup")):
        o.append(part(pid, rect(x, 324, 317, 371, C["mid_sub"], C["mid_line"], r=12),
                      text(x + 158.5, 352, wp, 21, bold=True, anchor="middle"),
                      text(x + 158.5, 377, sub, 16, bold=True, anchor="middle"),
                      text(x + 158.5, 401, "(M7-30)", 16, anchor="middle")))
    wp2 = [(icon_neural, "Graph-RL AI Control", "Reconfigures radio layers and power levels dynamically."),
           (icon_shield, "Certified Runtime Assurance", "Enforces a conformal coverage floor under power uncertainty.")]
    wp3 = [(icon_energy, "Multi-Vector Energy Planning", "Optimises batteries, hydrogen fuel cells and storage."),
           (icon_handshake, "Privacy-Preserving ADMM Optimisation", "Co-plans backup across operators without exposing site data.")]
    for pid, (ic, t, b), y in zip(("wp2-rl", "wp2-assure"), wp2, (416, 557)):
        o.append(part(pid, card(423, y, 297, 130, C["mid_card"], C["mid_line"], ic, t, b, icon_w=84)))
    for pid, (ic, t, b), y in zip(("wp3-energy", "wp3-admm"), wp3, (416, 557)):
        o.append(part(pid, card(755, y, 297, 130, C["mid_card"], C["mid_line"], ic, t, b, icon_w=84)))
    o.append(part("arrow-2", right_arrow(1075, 487)))
    # phase 3
    o.append(part("p3-panel", rect(1108, 242, 359, 488, C["p3_bg"], C["p3_line"], r=16), g(1156, 288, icon_testbed(0, 0), scale=0.82),
                  text(1336, 274, "PHASE 3: TESTBED", 19.5, bold=True, anchor="middle"),
                  text(1336, 300, "VALIDATION & DELIVERY", 19.5, bold=True, anchor="middle"),
                  text(1336, 330, "(WP4: M25-36)", 18, anchor="middle")))
    p3 = [(icon_monitor_storm, "Storm Outage Replay", "Recreates historical severe storm traces for testing."),
          (icon_5g, "5G Testbed Verification", "Executes hardware-in-the-loop power and communication co-simulation."),
          (icon_toolkit, "Open EaR Toolkit", "Releases open decision software and regulatory policy guidance.")]
    for pid, (ic, t, b), (y, h) in zip(("p3-replay", "p3-5g", "p3-toolkit"), p3, ((347, 106), (462, 126), (599, 110))):
        o.append(part(pid, card(1123, y, 332, h, C["p3_card"], C["p3_line"], ic, t, b, icon_w=88)))
    # certified target band
    o.append(part("impact-panel", rect(6, 744, W - 12, 84, C["gold_bg"], C["gold_line"], r=14),
                  text(172, 780, "CERTIFIED TARGET", 21, bold=True, anchor="middle"),
                  text(172, 806, "GUARANTEE & IMPACT", 21, bold=True, anchor="middle")))
    o.append(part("impact-guarantee", rect(345, 755, 494, 64, C["gold_card"], C["gold_card_line"], r=12), icon_check(376, 787),
                  f'<text x="410" y="782" font-size="17" fill="{C["ink"]}"><tspan font-weight="700">Certified Access Guarantee:</tspan> Assures 999 access</text>',
                  f'<text x="410" y="806" font-size="17" fill="{C["ink"]}">≥ <tspan font-style="italic">T</tspan> hours at probability ≥ 1-<tspan font-style="italic">α</tspan>.</text>'))
    o.append(part("impact-dno", rect(873, 755, 567, 64, C["gold_card"], C["gold_card_line"], r=12), icon_pylon(912, 787),
                  f'<text x="950" y="782" font-size="17" fill="{C["ink"]}"><tspan font-weight="700">Telecom-Aware Grid Priority:</tspan> Provides DNOs with</text>',
                  f'<text x="950" y="806" font-size="17" fill="{C["ink"]}">prioritised restoration maps for critical masts.</text>'))
    o.append("</svg>")
    return "".join(o)


def export(svg_path: Path, png_path: Path, pdf_path: Path, width_cm: float = 18.0, dpi: int = 600) -> tuple[int, int]:
    """Render with Chromium: PNG at the given dpi for the given printed width, and a vector PDF."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    px = round(width_cm / 2.54 * dpi)
    scale = px / W
    html = f'<html><head><style>html,body{{margin:0;padding:0;background:#fff}}</style></head><body>{svg_path.read_text(encoding="utf-8")}</body></html>'
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale)
        page.set_content(html)
        page.wait_for_timeout(300)
        page.locator("svg").screenshot(path=str(png_path))
        page.pdf(path=str(pdf_path), width=f"{W}px", height=f"{H + 1}px", print_background=True, page_ranges="1")
        browser.close()
    img = Image.open(png_path).convert("RGB")
    img.save(png_path, dpi=(dpi, dpi), optimize=True)
    return img.size


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw the BEACON architecture figure.")
    parser.add_argument("--export", action="store_true", help="also write the 600 dpi PNG and the PDF")
    args = parser.parse_args()
    svg = OUT / "beacon-architecture.svg"
    svg.write_text(build_svg(), encoding="utf-8")
    print(f"wrote {svg}")
    if args.export:
        size = export(svg, OUT / "beacon-architecture-600dpi.png", OUT / "beacon-architecture.pdf")
        print(f"wrote PNG {size[0]} x {size[1]} px at 600 dpi and a vector PDF")


if __name__ == "__main__":
    main()
