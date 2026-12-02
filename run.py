"""Start the BEACON website on this computer.

    python run.py                 # http://127.0.0.1:5000
    python run.py --port 8080     # another port
    python run.py --share         # reachable from other devices on the same network
"""
from __future__ import annotations

import argparse
import webbrowser
from threading import Timer

from beacon import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the BEACON website locally.")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--share", action="store_true", help="listen on all network interfaces")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    parser.add_argument("--debug", action="store_true", help="auto-reload on code changes")
    args = parser.parse_args()

    host = "0.0.0.0" if args.share else "127.0.0.1"
    url = f"http://127.0.0.1:{args.port}/"
    app = create_app()
    if not args.no_browser:
        Timer(1.2, lambda: webbrowser.open(url)).start()
    print(f"BEACON website running at {url}  (press Ctrl+C to stop)")
    app.run(host=host, port=args.port, debug=args.debug, use_reloader=args.debug)


if __name__ == "__main__":
    main()
