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
    ("/references/", "references/index.html"),
]
ROOT_LINK = re.compile(r'(href|src|action|data-root)="/([^"]*)"')


def relativise(html: str, depth: int) -> str:
    """Turn root-relative links into relative ones that also work from file://."""
    prefix = "../" * depth

    def fix(match: re.Match) -> str:
        attr, path = match.group(1), match.group(2)
        if attr == "data-root":
            return f'{attr}="{prefix or "./"}"'
        fragment = ""
        if "#" in path:
            path, fragment = path.split("#", 1)
            fragment = "#" + fragment
        if path == "" or path.endswith("/"):
            path += "index.html"
        return f'{attr}="{prefix}{path}{fragment}"'

    return ROOT_LINK.sub(fix, html)


def build(out_dir: Path) -> list[Path]:
    app = create_app("static")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    written = []
    with app.test_client() as client:
        for url, target in PAGES:
            response = client.get(url)
            if response.status_code != 200:
                raise RuntimeError(f"{url} returned {response.status_code}")
            depth = target.count("/")
            path = out_dir / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(relativise(response.get_data(as_text=True), depth), encoding="utf-8")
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
