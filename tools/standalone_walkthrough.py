"""Write the animated architecture walkthrough as one self-contained HTML file.

Fonts, styles, the figure and the script are embedded, so the file opens offline in any
browser: useful for meetings and for sending to partners.

    python tools/standalone_walkthrough.py            # English and Turkish into dist-walkthrough/
"""
from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from beacon import create_app  # noqa: E402

STATIC = ROOT / "beacon" / "static"


def data_uri(path: Path) -> str:
    kind = {".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png"}.get(path.suffix, "application/octet-stream")
    return f"data:{kind};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def standalone(lang: str) -> str:
    with create_app("static").test_client() as client:
        html = client.get(f"/walkthrough/?lang={lang}").get_data(as_text=True)
    css = (STATIC / "css" / "beacon.css").read_text(encoding="utf-8")
    css = re.sub(r"url\((['\"]?)\.\./([^)'\"]+)\1\)", lambda m: f'url("{data_uri(STATIC / m.group(2))}")', css)
    html = re.sub(r'<link rel="icon"[^>]*>', "", html)
    html = html.replace('<link rel="stylesheet" href="/static/css/beacon.css">', f"<style>{css}</style>")
    html = re.sub(r'<script src="/static/([^"]+)"[^>]*></script>',
                  lambda m: "<script>" + (STATIC / m.group(1)).read_text(encoding="utf-8").replace("</script", "<\\/script") + "</script>", html)
    html = html.replace('src="/static/img/beacon-architecture.svg"', f'src="{data_uri(STATIC / "img" / "beacon-architecture.svg")}"')
    html = re.sub(r'<ul class="lang-switch".*?</ul>', "", html, flags=re.S)
    html = re.sub(r'href="/[^"]*"', 'href="#"', html)
    return html


def main() -> None:
    out = ROOT / "dist-walkthrough"
    out.mkdir(exist_ok=True)
    for lang in ("en", "tr"):
        target = out / f"BEACON_walkthrough_{lang.upper()}.html"
        target.write_text(standalone(lang), encoding="utf-8")
        print(f"wrote {target} ({target.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
