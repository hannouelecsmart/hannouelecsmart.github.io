#!/usr/bin/env python3
"""
Switch the site between its two modes, then run scripts/build_all.py.

  planner   free non-commercial guide: no contact, no quote, no offer (no licence needed to be true)
  business  the commercial site: only with a licence (docs/LAUNCH.md)

The wording and the JSON-LD replaced by planner mode are kept in scripts/modes/business_backup.json
and put back, unchanged, by business mode. Edits made to those texts while in planner mode are lost then.

Usage: python scripts/set_mode.py planner|business
"""

from __future__ import annotations

import json
import re
import sys

from _lib import ROOT

sys.path.insert(0, str(ROOT / "scripts" / "modes"))
from planner_texts import LEGAL_PAGES, TEXTS  # noqa: E402

BACKUP = ROOT / "scripts" / "modes" / "business_backup.json"
LANGS = ("en", "fr", "ar")
BLOCK = re.compile(r'[ \t]*<script type="application/ld\+json">(?:(?!</script>)[\s\S])*?</script>\n?')


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, s):
    p.write_text(s, encoding="utf-8")


def dump(p, d):
    write(p, json.dumps(d, ensure_ascii=False, indent=2) + "\n")


def locale(lang):
    return ROOT / "assets" / "locales" / f"{lang}.json"


def root_pages():
    return sorted(ROOT.glob("*.html"))


def head_swap(html, pairs):
    """Replace texts in <head> only (the body between se:layout marks is rebuilt anyway)."""
    head, sep, rest = html.partition("</head>")
    for old, new in pairs:
        for enc in (lambda s: s, lambda s: s.replace("&", "&amp;")):
            head = head.replace('"' + enc(old) + '"', '"' + enc(new) + '"').replace(">" + enc(old) + "<", ">" + enc(new) + "<")
    return head + sep + rest


def flag(value):
    p = ROOT / "scripts" / "site_config.py"
    write(p, re.sub(r"^PLANNER = \w+", f"PLANNER = {value}", read(p), flags=re.M))


def to_planner():
    if BACKUP.exists():
        raise SystemExit("already in planner mode (scripts/modes/business_backup.json exists)")
    saved = {"locales": {}, "legal": {}, "jsonld": {}, "heads": {}}
    for i, lang in enumerate(LANGS):
        d = json.loads(read(locale(lang)))
        saved["locales"][lang] = {k: d.get(k) for k in TEXTS}
        for k, v in TEXTS.items():
            if k in d:
                d[k] = v[i]
        dump(locale(lang), d)
    for pid, page in LEGAL_PAGES.items():
        p = ROOT / "data" / "legal" / f"{pid}.json"
        saved["legal"][pid] = json.loads(read(p))
        dump(p, page)
    for p in root_pages():
        html = read(p)
        saved["heads"][p.name] = html.partition("</head>")[0]
        html = head_swap(html, [(saved["locales"]["en"][k], TEXTS[k][0]) for k in TEXTS if saved["locales"]["en"][k]])
        for m in BLOCK.finditer(html):
            if '"LocalBusiness"' in m.group(0):
                html = html.replace(m.group(0), "", 1)
                break
        write(p, html)
    dump(BACKUP, saved)
    flag("True")


def to_business():
    if not BACKUP.exists():
        raise SystemExit("already in business mode (no scripts/modes/business_backup.json)")
    saved = json.loads(read(BACKUP))
    for lang in LANGS:
        d = json.loads(read(locale(lang)))
        for k, v in saved["locales"][lang].items():
            if v is None:
                d.pop(k, None)
            else:
                d[k] = v
        dump(locale(lang), d)
    for pid, page in saved["legal"].items():
        dump(ROOT / "data" / "legal" / f"{pid}.json", page)
    for name, head in saved["heads"].items():
        p = ROOT / name
        if p.exists():
            _, sep, rest = read(p).partition("</head>")
            write(p, head + sep + rest)
    BACKUP.unlink()
    flag("False")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("planner", "business"):
        raise SystemExit(__doc__)
    to_planner() if mode == "planner" else to_business()
    print(f"mode: {mode}. Now run: python scripts/build_all.py")
