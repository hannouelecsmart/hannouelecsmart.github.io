#!/usr/bin/env python3
"""
Legal pages as static HTML: privacy.html, terms.html, after-sales.html (and fr/, ar/).

Texts: data/legal/<id>.json — "title" and "body" in en/fr/ar; body is a list of blocks
{"h2": text} {"p": text} {"ul": [text, ...]}. The operator block comes from site_config.LEGAL:
only filled values are printed. build_layout.py puts this between the header and the footer.
"""

from __future__ import annotations

import json

from _lib import ROOT, t
from _ui import Page, crumbs, esc
from site_config import DRAFT, EMAIL, LEGAL, PHONE_TEL, PHONE_TXT

PAGES = ("privacy", "terms", "after-sales")
LABELS = {
    "trade_name": {"en": "Trade name", "fr": "Nom commercial", "ar": "الاسم التجاري"},
    "licence_no": {"en": "Trade licence no.", "fr": "Licence commerciale n°", "ar": "رقم الرخصة التجارية"},
    "licensing_authority": {"en": "Licensing authority", "fr": "Autorité de délivrance", "ar": "الجهة المرخِّصة"},
    "address": {"en": "Address", "fr": "Adresse", "ar": "العنوان"},
    "trn": {"en": "Tax registration no. (TRN)", "fr": "N° fiscal (TRN)", "ar": "رقم التسجيل الضريبي"},
}


def _block(b: dict) -> str:
    if "h2" in b:
        return f"<h2>{esc(b['h2'])}</h2>"
    if "ul" in b:
        return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in b["ul"]) + "</ul>"
    return f"<p>{esc(b['p'])}</p>"


def legal(lang: str, pid: str) -> str:
    p = Page(lang)
    d = json.loads((ROOT / "data" / "legal" / f"{pid}.json").read_text(encoding="utf-8"))
    rows = "".join(f"<li>{esc(LABELS[k][lang])}: <bdi>{esc(v)}</bdi></li>" for k, v in LEGAL.items() if v)
    contacts = " · ".join(x for x in (
        f'<a href="tel:{PHONE_TEL}" dir="ltr">{PHONE_TXT}</a>' if PHONE_TEL else "",
        f'<a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a>' if EMAIL else "") if x)
    return (
        '<div class="wrap pd-wrap art-wrap">'
        + crumbs([(p.s("breadcrumb_home"), p.base), (t(d["title"], lang), None)])
        + '<header class="art-head">'
        f'<p class="kicker">{p.e("legal_updated") if DRAFT else p.e("legal_title")}</p>'
        f'<h1 class="h2">{esc(t(d["title"], lang))}</h1></header>'
        '<div class="art-body">' + "".join(_block(b) for b in d["body"][lang])
        + (f"<ul>{rows}</ul>" if rows else "")
        + (f"<p>{contacts}</p>" if contacts else "")
        + '</div></div>'
    )
