"""Export the website as plain HTML files in dist/.

The static copy needs no Python: open dist/index.html directly, or upload the
folder to any web host (university web space, GitHub Pages, SharePoint).
The EaR Lab uses precomputed scenarios and the letter builder runs in the
browser; forms that store data are replaced by a contact note.

    python build_static.py            # writes dist/
    python build_static.py --out site # another folder
"""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from beacon import create_app

PAGES = [
    ("/", "index.html"),
    ("/research/", "research/index.html"),
    ("/work-programme/", "work-programme/index.html"),
    ("/ear-lab/", "ear-lab/index.html"),
    ("/visualisations/", "visualisations/index.html"),
    ("/real-data/", "real-data/index.html"),
    ("/team/", "team/index.html"),
    ("/work-with-us/", "work-with-us/index.html"),
    ("/landscape/", "landscape/index.html"),
    ("/walkthrough/", "walkthrough/index.html"),
    ("/references/", "references/index.html"),
]
ROOT_LINK = re.compile(r'(href|src|action|data-root)="/([^"]*)"')
LANGS = ("en", "tr", "zh", "ar")


def _target(path: str, lang: str) -> str:
    if path == "" or path.endswith("/"):
        path += "index.html"
    if path.startswith("static/") or lang == "en":
        return path
    return f"{lang}/{path}"


def relativise(html: str, depth: int, lang: str = "en") -> str:
    """Turn root-relative links into relative ones that also work from file://.

    English pages sit at the root and the other languages in tr/, zh/ and ar/; static assets
    are shared. Language-switch links (/__lang__/<code>/<page>) point at the same page in
    the other language's folder."""
    prefix = "../" * depth

    def fix(match: re.Match) -> str:
        attr, path = match.group(1), match.group(2)
        if attr == "data-root":
            root = "" if lang == "en" else f"{lang}/"
            return f'{attr}="{prefix + root or "./"}"'
        fragment = ""
        if "#" in path:
            path, fragment = path.split("#", 1)
            fragment = "#" + fragment
        if path.startswith("__lang__/"):
            _, code, rest = path.split("/", 2)
            return f'{attr}="{prefix}{_target(rest, code)}{fragment}"'
        return f'{attr}="{prefix}{_target(path, lang)}{fragment}"'

    return ROOT_LINK.sub(fix, html)


def build(out_dir: Path, languages: tuple[str, ...] = LANGS) -> list[Path]:
    app = create_app("static")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    written = []
    with app.test_client() as client:
        for lang in languages:
            for url, target in PAGES:
                response = client.get(f"{url}?lang={lang}")
                if response.status_code != 200:
                    raise RuntimeError(f"{url} ({lang}) returned {response.status_code}")
                rel = target if lang == "en" else f"{lang}/{target}"
                path = out_dir / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(relativise(response.get_data(as_text=True), rel.count("/"), lang), encoding="utf-8")
                written.append(path)
    shutil.copytree(Path(app.static_folder), out_dir / "static")
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Export the BEACON website as static HTML.")
    parser.add_argument("--out", default="dist")
    args = parser.parse_args()
    pages = build(Path(args.out))
    print(f"Wrote {len(pages)} pages to {Path(args.out).resolve()}")
    print("Open index.html in a browser, or upload the folder to a web host.")


if __name__ == "__main__":
    main()
