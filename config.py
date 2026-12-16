"""Configuration for the BEACON website.

Values can be overridden with environment variables so the same code runs on a
laptop, a university server or a static host without edits.
"""
from __future__ import annotations

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def _secret_key() -> str:
    """Return a stable secret key: env var first, then a key file in instance/."""
    env_key = os.environ.get("BEACON_SECRET_KEY")
    if env_key:
        return env_key
    INSTANCE_DIR.mkdir(exist_ok=True)
    key_file = INSTANCE_DIR / "secret_key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32), encoding="utf-8")
    return key_file.read_text(encoding="utf-8").strip()


class Config:
    """Default configuration used for local presentations."""

    SECRET_KEY = _secret_key()
    SITE_MODE = "server"                      # "server" or "static"
    SITE_URL = os.environ.get("BEACON_SITE_URL", "")
    CONTACT_EMAIL = os.environ.get("BEACON_CONTACT_EMAIL", "")
    DATABASE_PATH = Path(os.environ.get("BEACON_DB", INSTANCE_DIR / "beacon.sqlite3"))
    MAX_CONTENT_LENGTH = 64 * 1024            # forms are small; reject large posts
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    EAR_MAX_SAMPLES = 2000
    JSON_SORT_KEYS = False
    TESTING = False
    LIVE_DATA = os.environ.get("BEACON_LIVE_DATA", "1") != "0"   # fetch live DNO power-cut feeds
    DATA_DIR = Path(os.environ.get("BEACON_DATA_DIR", BASE_DIR / "data"))
    HISTORIC_CACHE = INSTANCE_DIR / "historic_cache.json"


class StaticExportConfig(Config):
    """Used by build_static.py: pages are rendered once and written to disk."""

    SITE_MODE = "static"


class TestConfig(Config):
    """Used by the unit tests: isolated database, CSRF still enforced."""

    TESTING = True
    DATABASE_PATH = INSTANCE_DIR / "test_beacon.sqlite3"
    LIVE_DATA = False                         # tests never touch the network; they use the real snapshot
    HISTORIC_CACHE = None


CONFIGS = {
    "default": Config,
    "static": StaticExportConfig,
    "test": TestConfig,
}
