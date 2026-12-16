"""SVG chart of the UK funding landscape around BEACON (drawn on the server, works offline)."""
from __future__ import annotations

import math
from html import escape

THEME_COLOURS = {"telecom": "#2F5D9F", "energy": "#3C7A4F", "cross": "#8A5A9E"}


def landscape_svg(projects: list[dict], beacon: dict, width: int = 960, height: int = 560) -> str:
    left, right, top, bottom = 84, 30, 30, 70
    pw, ph = width - left - right, height - top - bottom

    def px(x: float) -> float:
        return left + x * pw

    def py(y: float) -> float:
        return top + (1 - y) * ph

    out = [f'<svg viewBox="0 0 {width} {height}" class="landscape-svg" role="img" '
           f'aria-label="Recent UKRI and EPSRC awards placed by focus, from energy systems to telecom networks and from normal operation to resilience in outages. BEACON sits in the open area for telecom resilience in grid outages.">']
    # gap highlight: telecom x crisis quadrant
    out.append(f'<rect x="{px(0.55):.1f}" y="{py(1):.1f}" width="{px(1) - px(0.55):.1f}" height="{py(0.62) - py(1):.1f}" rx="14" class="ls-gap"/>')
    out.append(f'<text x="{px(0.97):.1f}" y="{py(0.97) + 4:.1f}" text-anchor="end" class="ls-gap-label">Open: 999 access in grid outages</text>')
    # axes and midlines
    out.append(f'<line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(1):.1f}" y2="{py(0):.1f}" class="ls-axis"/>')
    out.append(f'<line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(0):.1f}" y2="{py(1):.1f}" class="ls-axis"/>')
    out.append(f'<line x1="{px(0.5):.1f}" y1="{py(0):.1f}" x2="{px(0.5):.1f}" y2="{py(1):.1f}" class="ls-mid"/>')
    out.append(f'<line x1="{px(0):.1f}" y1="{py(0.5):.1f}" x2="{px(1):.1f}" y2="{py(0.5):.1f}" class="ls-mid"/>')
    out.append(f'<text x="{px(0):.1f}" y="{py(0) + 26:.1f}" class="ls-tick">Energy systems</text>')
    out.append(f'<text x="{px(1):.1f}" y="{py(0) + 26:.1f}" text-anchor="end" class="ls-tick">Telecom networks</text>')
    out.append(f'<text x="{px(0.5):.1f}" y="{py(0) + 52:.1f}" text-anchor="middle" class="ls-axis-title">Main focus of the award</text>')
    out.append(f'<text transform="translate({left - 52},{py(0.5):.1f}) rotate(-90)" text-anchor="middle" class="ls-axis-title">Normal operation to outage resilience</text>')
    out.append(f'<text x="{left - 12}" y="{py(0) - 4:.1f}" text-anchor="end" class="ls-tick">Normal</text>')
    out.append(f'<text x="{left - 12}" y="{py(1) + 12:.1f}" text-anchor="end" class="ls-tick">Outages</text>')
    # projects
    for p in sorted(projects, key=lambda p: -(p.get("value_m") or 0)):
        r = 9 + 5.2 * math.sqrt(p["value_m"]) if p.get("value_m") else 10
        cx, cy = px(p["x"]), py(p["y"])
        colour = THEME_COLOURS.get(p["theme"], "#5F687A")
        cls = "ls-dot ls-team" if p.get("team") else "ls-dot"
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{colour}" class="{cls}"><title>{escape(p["name"])}: {escape(p["focus"])}</title></circle>')
        anchor, dx = ("end", -r - 6) if p["x"] > 0.6 else ("start", r + 6)
        out.append(f'<text x="{cx + dx:.1f}" y="{cy + 4:.1f}" text-anchor="{anchor}" class="ls-label">{escape(p["name"])}</text>')
    # BEACON
    bx, by = px(beacon["x"]), py(beacon["y"])
    out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="22" class="ls-beacon-halo"/>')
    out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="11" class="ls-beacon"/>')
    out.append(f'<text x="{bx - 30:.1f}" y="{by + 5:.1f}" text-anchor="end" class="ls-beacon-label">BEACON</text>')
    out.append("</svg>")
    return "".join(out)
