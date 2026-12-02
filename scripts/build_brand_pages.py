#!/usr/bin/env python3
"""
Brand pages as static HTML (redesign phase 7, wave 4).

`brands(lang)`   — brands.html: the ledger of every brand described here (logo, origin,
                   tagline, protocols), then the contact block.
`brand(lang, id)` — brands/<id>.html: the brand's hero (logo, facts, protocols, description,
                   website), and the other brands.

Data: data/brands_index.json and data/brands/<id>.json ("protocols": the technology names
the brand works with). The head of each page (title, meta, JSON-LD) stays with
build_brands.py; build_layout.py puts this between the header and the footer.
"""

from __future__ import annotations

import json

from _icons import ic
from _lib import LANGS, ROOT, t
from _ui import Page, brand_mark, crumbs, data, esc, protos, ruler
from build_home import contact


def _brand(bid: str) -> dict:
    f = ROOT / "data" / "brands" / f"{bid}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def brands(lang: str) -> str:
    p, d = Page(lang), data()
    rows = []
    for b in d["brands"]:
        full = _brand(b["id"])
        origin = esc(p.country(b.get("country_of_origin", "")))
        if full.get("founded"):
            origin += " · " + p.e("since", y=full["founded"])
        logo = brand_mark(b, decorative=True)  # the name as text when the brand has no logo file
        rows.append(
            '<article class="ledger-row crop-host">'
            f'<div class="ledger-logo recess crop">{logo}</div>'
            f'<div><div class="ledger-name"><h2 class="h3"><a href="{p.brand_url(b["id"])}">{esc(b["brand"])}</a></h2>'
            f'<span class="ledger-origin">{origin}</span></div>'
            f'<p class="ledger-tag">{esc(t(b.get("tagline"), lang))}</p></div>'
            f'<div class="ledger-focus">{protos(b.get("protocols"))}</div>'
            '<div class="ledger-count"></div>'
            '</article>')
    return (
        '<section class="page-head"><div class="wrap">'
        + crumbs([(p.s("breadcrumb_home"), p.base), (p.s("nav_brands"), None)])
        + '<div class="page-head-grid"><div class="reveal">'
        f'<p class="kicker">{p.e("brands_kicker", n=p.count(len(d["brands"]), "brand"))}</p>'
        f'<h1 class="h2">{p.e("brands_hero_title")}</h1></div><p class="lead">{p.e("brands_hero_subtitle")}</p></div></div></section>'
        '<section class="wrap"><div class="ledger">' + "".join(rows) + '</div></section>'
        + contact(p)
    )


def brand(lang: str, bid: str) -> str:
    p, d = Page(lang), data()
    b = _brand(bid)
    name = b.get("brand", bid)
    techs = b.get("protocols") or []
    country = esc(p.country(b.get("country_of_origin", "")))

    logo = (f'<img src="{esc(b["logo"])}" alt="{esc(name)}">' if b.get("logo") else f'<span class="h2">{esc(name)}</span>')
    hero = (
        '<section class="brand-hero reveal">'
        f'<div class="brand-hero-logo recess crop static">{logo}</div>'
        f'<div class="brand-hero-body"><p class="kicker">{country}</p>'
        f'<h1 class="display brand-name">{esc(name)}</h1>'
        f'<p class="lead brand-tag">{esc(t(b.get("tagline"), lang))}</p>'
        '<dl class="facts">'
        f'<div><dt>{p.e("founded")}</dt><dd class="big">{esc(b.get("founded") or "—")}</dd></div>'
        f'<div><dt>{p.e("country")}</dt><dd>{country}</dd></div>'
        + (f'<div><dt>{p.e("pd_protocols")}</dt><dd>{protos(techs, p)}</dd></div>' if techs else "") +
        '</dl>'
        f'<div class="prose"><p>{esc(t(b.get("description"), lang))}</p></div>'
        + (f'<a class="link-arrow" href="{esc(b["website"])}" target="_blank" rel="noopener">{p.e("website")}{ic("ext")}</a>' if b.get("website") else "")
        + '</div></section>'
    )

    others = "".join(f'<a class="mini-brand" href="{p.brand_url(x["id"])}" title="{esc(x["brand"])}">{brand_mark(x)}</a>'
                     for x in d["brands"] if x["id"] != bid)
    return (
        '<div class="wrap pd-wrap">'
        + crumbs([(p.s("breadcrumb_home"), p.base), (p.s("nav_brands"), f"{p.base}brands.html"), (name, None)])
        + hero + '</div>'
        '<section class="sec-tight"><div class="wrap">' + ruler(p.s("other_brands"))
        + f'<div class="mini-brands">{others}</div></div></section>'
    )


if __name__ == "__main__":
    for l in LANGS:
        print(l, len(brands(l)), len(brand(l, "zennio")), "chars")
