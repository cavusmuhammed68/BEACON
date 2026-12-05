"""Site languages: English (source), Turkish, Chinese and Arabic (right to left).

Pages are written in English. For another language the rendered HTML passes through a
message catalogue: every text node and accessible label whose exact English text is in the
catalogue is replaced. Anything not in the catalogue stays in English, so a missing
translation never breaks a page. Letters of support stay in English on purpose: they go to
UK funders. Reference entries keep their original titles.
"""
from __future__ import annotations

import re

from .ar import MESSAGES as AR
from .tr import MESSAGES as TR
from .zh import MESSAGES as ZH

LANGUAGES = {
    "en": {"name": "English", "short": "EN", "dir": "ltr"},
    "tr": {"name": "Türkçe", "short": "TR", "dir": "ltr"},
    "zh": {"name": "中文", "short": "中文", "dir": "ltr"},
    "ar": {"name": "العربية", "short": "عربي", "dir": "rtl"},
}
CATALOGUES = {"tr": TR, "zh": ZH, "ar": AR}
DEFAULT = "en"

_TEXT = re.compile(r">([^<>]+)<")
_ATTR = re.compile(r'\b(aria-label|title|alt|placeholder)="([^"]+)"')
_SKIP = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--notranslate-->.*?<!--/notranslate-->)", re.S)
_SPACE = re.compile(r"\s+")


def normalise(text: str) -> str:
    return _SPACE.sub(" ", text).strip()


_COMPILED: dict[str, list] = {}


def _patterns(lang: str) -> list:
    """Catalogue keys with {0}, {1} ... placeholders match sentences that carry live numbers."""
    if lang not in _COMPILED:
        out = []
        for key, value in CATALOGUES.get(lang, {}).items():
            if "{0}" in key:
                regex = re.escape(key)
                for i in range(6):
                    regex = regex.replace(re.escape("{%d}" % i), "(.+?)")
                out.append((re.compile(regex), value))
        _COMPILED[lang] = out
    return _COMPILED[lang]


def pick(value: str | None) -> str:
    return value if value in LANGUAGES else DEFAULT


def translate_html(html: str, lang: str) -> str:
    """Translate one rendered page; scripts, styles and marked blocks are left as they are."""
    lang = pick(lang)
    if lang == DEFAULT:
        return html
    messages = CATALOGUES.get(lang, {})
    patterns = _patterns(lang)

    def lookup(key: str) -> str | None:
        if key in messages:
            return messages[key]
        for regex, template in patterns:
            m = regex.fullmatch(key)
            if m:
                return template.format(*m.groups())
        return None

    def text(match: re.Match) -> str:
        raw = match.group(1)
        key = normalise(raw)
        found = lookup(key) if key else None
        if found is None:
            return match.group(0)
        lead = raw[: len(raw) - len(raw.lstrip())]
        tail = raw[len(raw.rstrip()):]
        return f">{lead}{found}{tail}<"

    def attr(match: re.Match) -> str:
        found = lookup(normalise(match.group(2)))
        return f'{match.group(1)}="{found}"' if found is not None else match.group(0)

    parts = _SKIP.split(html)
    for i, part in enumerate(parts):
        if i % 2 == 0:          # outside scripts, styles and no-translate blocks
            parts[i] = _ATTR.sub(attr, _TEXT.sub(text, part))
    out = "".join(parts)
    meta = LANGUAGES[lang]
    return re.sub(r'<html lang="[^"]*"', f'<html lang="{lang}" dir="{meta["dir"]}"', out, count=1)


def extract(html: str) -> list[str]:
    """English strings on a page that a catalogue can translate (used to build catalogues)."""
    found = []
    parts = _SKIP.split(html)
    for i, part in enumerate(parts):
        if i % 2:
            continue
        for m in _TEXT.finditer(part):
            key = normalise(m.group(1))
            if re.search(r"[A-Za-z]{2}", key) and not re.fullmatch(r"[\w.+-]+@[\w.-]+|https?://\S+", key):
                found.append(key)
        for m in _ATTR.finditer(part):
            key = normalise(m.group(2))
            if re.search(r"[A-Za-z]{2}", key):
                found.append(key)
    return found
