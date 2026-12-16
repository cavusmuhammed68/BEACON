"""Housekeeping commands for the BEACON website.

    python manage.py export-interest [file.csv]   # expressions of interest to CSV
    python manage.py count-interest                # how many partners registered
    python manage.py build-static [--out dist]     # same as build_static.py
    python manage.py test                          # run the test suite
    python manage.py check                         # smoke-test every page and the API
    python manage.py refresh-live                  # save a fresh snapshot of the live DNO power-cut feeds
    python manage.py fetch-historic                # download historic outage CSVs (needs free portal API keys)
    python manage.py export-historic               # save the archive results to data/historic_summary.json
"""
from __future__ import annotations

import argparse
import sys
import unittest
from pathlib import Path

from beacon import create_app


def export_interest(path: str | None) -> None:
    store = create_app().extensions["interest_store"]
    csv_text = store.export_csv()
    if path:
        Path(path).write_text(csv_text, encoding="utf-8-sig")
        print(f"Saved {store.count()} records to {Path(path).resolve()}")
    else:
        sys.stdout.write(csv_text)


def refresh_live() -> None:
    from beacon.services.live_outages import save_snapshot
    data = save_snapshot()
    for key, info in data["sources"].items():
        print(f"{key}: {info['count']} records at {info['fetched_at']}")
    print(f"Snapshot saved with {len(data['records'])} power cuts.")


def fetch_historic() -> None:
    import os
    import urllib.request
    from config import Config
    from beacon.services.historic_outages import HISTORIC_SOURCES
    Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    fetched = 0
    for src in HISTORIC_SOURCES:
        key = os.environ.get(src["env"], "").strip()
        if not key:
            print(f"skip  {src['dno']}, {src['title']}: set {src['env']} or download by hand from {src['page']}")
            continue
        target = Config.DATA_DIR / f"{src['dataset']}.csv"
        request = urllib.request.Request(src["csv"], headers={"Authorization": f"Apikey {key}", "User-Agent": "BEACON-research-website/1.0"})
        print(f"get   {src['dno']}, {src['title']} ...", flush=True)
        with urllib.request.urlopen(request, timeout=600) as response, target.open("wb") as out:
            while chunk := response.read(1 << 20):
                out.write(chunk)
        lines = sum(1 for _ in target.open("rb")) - 1
        print(f"saved {target} ({lines:,} rows)")
        fetched += 1
    print(f"{fetched} file(s) downloaded. Restart the website to see them on the Real data page.")


def export_historic() -> None:
    from config import Config
    from beacon.services.historic_outages import export_summary
    target = export_summary(Config.DATA_DIR, Config.HISTORIC_CACHE)
    print(f"Saved {target} ({target.stat().st_size // 1024} kB). Commit this file; keep the CSV files out of Git.")


def check() -> int:
    app = create_app("test")
    failures = 0
    with app.test_client() as client:
        for url in ("/", "/research/", "/work-programme/", "/ear-lab/", "/visualisations/", "/real-data/", "/team/",
                    "/work-with-us/", "/references/", "/api/health", "/api/ear?severity=0.7", "/api/work-packages",
                    "/api/live-outages"):
            status = client.get(url).status_code
            ok = status == 200
            failures += 0 if ok else 1
            print(f"{'ok  ' if ok else 'FAIL'} {status} {url}")
    print("All pages and endpoints respond." if not failures else f"{failures} checks failed.")
    return failures


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    exp = sub.add_parser("export-interest")
    exp.add_argument("path", nargs="?")
    sub.add_parser("count-interest")
    stat = sub.add_parser("build-static")
    stat.add_argument("--out", default="dist")
    sub.add_parser("test")
    sub.add_parser("check")
    sub.add_parser("refresh-live")
    sub.add_parser("fetch-historic")
    sub.add_parser("export-historic")
    args = parser.parse_args()

    if args.command == "export-interest":
        export_interest(args.path)
    elif args.command == "count-interest":
        print(create_app().extensions["interest_store"].count())
    elif args.command == "build-static":
        from build_static import build
        pages = build(Path(args.out))
        print(f"Wrote {len(pages)} pages to {Path(args.out).resolve()}")
    elif args.command == "test":
        suite = unittest.defaultTestLoader.discover("tests")
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)
    elif args.command == "check":
        sys.exit(1 if check() else 0)
    elif args.command == "refresh-live":
        refresh_live()
    elif args.command == "fetch-historic":
        fetch_historic()
    elif args.command == "export-historic":
        export_historic()


if __name__ == "__main__":
    main()
