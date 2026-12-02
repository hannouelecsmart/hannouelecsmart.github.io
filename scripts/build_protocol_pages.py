#!/usr/bin/env python3
"""
Protocol pages as static HTML: protocols/<id>.html (and fr/, ar/).

`protocol(lang, id)` — the protocol's hero (logo, facts, description), how an installation
works (a diagram), when to choose it, the brands that work with it, the projects that used it,
its articles, then the contact block.

Data: data/protocols/<id>.json (texts in en/fr/ar, the technology names it covers in "match")
joined with brands_index.json and projects_index.json. A brand belongs to a protocol when one
of its "protocols" is in "match"; a project, when it lists the protocol in "extra_protocols".
The head of each page (title, meta, JSON-LD) is written by build_protocols.py; build_layout.py
puts this between the header and the footer.

The diagram is drawn per protocol (DIAGRAMS below, picked by the file's "diagram"); its labels
come from the file's "diagram_labels", and a label may break over two lines with "\\n".
"""

from __future__ import annotations

import json

from _diagram import DEV_ICONS, graph_diagram
from _lib import LANGS, ROOT, t
from _ui import Page, brand_mark, crumbs, data, esc, proto_mark, protos, ruler
from build_article_pages import latest
from build_home import contact, plate


def load(pid: str) -> dict:
    f = ROOT / "data" / "protocols" / f"{pid}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def brands_of(pr: dict, brands: list) -> list:
    """The brands (brands_index.json entries) whose "protocols" include one of the protocol's names."""
    names = {m.lower() for m in pr.get("match") or []}
    return [b for b in brands if any(str(x).lower() in names for x in b.get("protocols") or [])]


def projects_of(pr: dict, d: dict) -> list:
    names = {m.lower() for m in pr.get("match") or []}
    out = []
    for pj in d["projects"]:
        full = d["full"].get(pj["id"]) or {}
        if any(str(x).lower() in names for x in full.get("extra_protocols") or []):
            out.append(pj)
    return out


# ---------------- Diagrams ----------------

def knx_diagram(x: dict, title: str) -> str:
    """The bus as a yellow line on black glass; six devices hang off it; the actuators drive the
    lights and shutters, the climate gateway the air conditioning, the IP interface reaches the app."""
    W = 140

    def dev(cx, key):
        lines = x[key].split("\n")
        iy, ty = (183, (224, 245)) if len(lines) > 1 else (190, (236,))
        txt = "".join(f'<text x="{cx}" y="{y}" class="kd-t">{esc(l)}</text>' for l, y in zip(lines, ty))
        return (f'<g><line x1="{cx}" y1="150" x2="{cx}" y2="178" class="kd-drop"/>'
                f'<rect x="{cx - W // 2}" y="178" width="{W}" height="82" rx="10" class="kd-box"/>'
                f'<g transform="translate({cx - 13} {iy}) scale(1.0833)" class="kd-ic">{DEV_ICONS[key]}</g>{txt}</g>')

    def pill(cx, key):
        return (f'<line x1="{cx}" y1="278" x2="{cx}" y2="294" class="kd-load"/>'
                f'<rect x="{cx - 60}" y="294" width="120" height="40" rx="20" class="kd-pill"/>'
                f'<text x="{cx}" y="314" class="kd-t">{esc(x[key])}</text>')

    C = [90, 242, 394, 546, 698, 850]
    keys = ("buttons", "thermostat", "panel", "actuators", "gateway", "ip")
    return (
        f'<figure class="kd dark"><svg viewBox="0 0 940 390" role="img" aria-label="{esc(title)}">'
        '<rect x="20" y="40" width="190" height="56" rx="10" class="kd-box kd-ps"/>'
        f'<text x="115" y="68" class="kd-t">{esc(x["power"])}</text>'
        '<line x1="115" y1="96" x2="115" y2="150" class="kd-drop"/>'
        '<line x1="20" y1="150" x2="920" y2="150" class="kd-bus"/>'
        f'<text x="570" y="126" class="kd-bus-t">{esc(x["bus"])}</text>'
        + "".join(dev(c, k) for c, k in zip(C, keys))
        + f'<line x1="{C[3]}" y1="260" x2="{C[3]}" y2="278" class="kd-load"/>'
          '<line x1="440" y1="278" x2="568" y2="278" class="kd-load"/>'
        + pill(440, "lights") + pill(568, "shutters")
        + f'<line x1="{C[4]}" y1="260" x2="{C[4]}" y2="278" class="kd-load"/>' + pill(C[4], "ac")
        + f'<text x="{C[5]}" y="364" class="kd-t kd-y">{esc(x["app"])}</text>'
        + f'<path d="M{C[5] + 24} 260 C {C[5] + 62} 286, {C[5] + 62} 322, {C[5] + 34} 346" class="kd-wifi"/>'
        '</svg></figure>')


DIAGRAMS = {"knx": knx_diagram}


# ---------------- Protocols list (protocols.html) ----------------

def ordered(d: dict) -> list:
    """Every protocol, the one with the most brands first (then by name)."""
    return sorted(d["protocols"], key=lambda pr: (-len(brands_of(pr, d["brands"])), pr["name"].lower()))


def protocols(lang: str) -> str:
    p, d = Page(lang), data()
    rows = []
    for pr in ordered(d):
        mine = brands_of(pr, d["brands"])
        rows.append(
            '<article class="ledger-row crop-host">'
            f'<div class="ledger-logo recess crop">{proto_mark(pr, decorative=True)}</div>'
            f'<div><div class="ledger-name"><h2 class="h3"><a href="{p.protocol_url(pr["id"])}">{esc(pr["name"])}</a></h2>'
            f'<span class="ledger-origin">{esc(t(pr.get("kicker"), lang))}</span></div>'
            f'<p class="ledger-tag">{esc(t(pr.get("tagline"), lang))}</p></div>'
            '<div class="ledger-focus"></div>'
            f'<div class="ledger-count"><b>{len(mine)}</b><span>{p.e("proto_brands")}</span></div>'
            '</article>')
    return (
        '<section class="page-head"><div class="wrap">'
        + crumbs([(p.s("breadcrumb_home"), p.base), (p.s("nav_protocols"), None)])
        + '<div class="page-head-grid"><div class="reveal">'
        f'<p class="kicker">{p.e("protocols_kicker", n=p.count(len(d["protocols"]), "protocol"))}</p>'
        f'<h1 class="h2">{p.e("protocols_hero_title")}</h1></div><p class="lead">{p.e("protocols_hero_subtitle")}</p></div></div></section>'
        '<section class="wrap"><div class="ledger">' + "".join(rows) + '</div></section>'
        + contact(p)
    )


# ---------------- Page ----------------

def protocol(lang: str, pid: str) -> str:
    p, d = Page(lang), data()
    pr = load(pid)
    name = pr.get("name", pid)
    brands = brands_of(pr, d["brands"])
    projs = projects_of(pr, d)

    logo = proto_mark(pr)
    facts = ([(p.s("proto_standard"), esc(pr["standard"]), "")] if pr.get("standard") else []) \
        + ([(p.s("proto_medium"), esc(t(pr["medium"], lang)), "")] if pr.get("medium") else []) \
        + [(p.s("proto_brands"), str(len(brands)), "big")]
    hero = (
        '<section class="brand-hero reveal">'
        f'<div class="brand-hero-logo recess crop static">{logo}</div>'
        f'<div class="brand-hero-body"><p class="kicker">{esc(t(pr.get("kicker"), lang))}</p>'
        f'<h1 class="display brand-name">{esc(name)}</h1>'
        f'<p class="lead brand-tag">{esc(t(pr.get("tagline"), lang))}</p>'
        '<dl class="facts">' + "".join(f'<div><dt>{esc(k)}</dt><dd{f" class={chr(34)}{c}{chr(34)}" if c else ""}>{v}</dd></div>' for k, v, c in facts)
        + '</dl>'
        f'<div class="prose"><p>{esc(t(pr.get("description"), lang))}</p></div></div></section>'
    )

    out = ('<div class="wrap pd-wrap">'
           + crumbs([(p.s("breadcrumb_home"), p.base), (p.s("nav_protocols"), f"{p.base}protocols.html"), (name, None)])
           + hero + '</div>')

    if pr.get("diagram_labels"):
        how = p.s("proto_how", name=name)
        labels = pr["diagram_labels"][lang]
        fig = graph_diagram(pr["graph"], labels, how) if pr.get("graph") else DIAGRAMS[pr["diagram"]](labels, how)
        out += ('<section class="sec-tight"><div class="wrap">' + ruler(how, p.s("proto_diagram")) + fig + '</div></section>')

    yes = (pr.get("when") or {}).get(lang) or []
    if yes:
        no = t(pr.get("less_suited"), lang)
        out += ('<section class="sec-tight"><div class="wrap">' + ruler(p.s("proto_when", name=name), p.s("proto_fit"))
                + '<div class="kw"><ul class="kw-yes">' + "".join(f'<li><span>{esc(s)}</span></li>' for s in yes) + '</ul>'
                + (f'<div class="kw-no"><p class="label-sm">{p.e("proto_less")}</p><p>{esc(no)}</p></div>' if no else "")
                + '</div></div></section>')

    if brands:
        rows = []
        for b in brands:
            f = ROOT / "data" / "brands" / f"{b['id']}.json"
            full = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            origin = esc(p.country(b.get("country_of_origin", "")))
            if full.get("founded"):
                origin += " · " + p.e("since", y=full["founded"])
            rows.append(
                '<article class="ledger-row crop-host">'
                f'<div class="ledger-logo recess crop">{brand_mark(b, decorative=True)}</div>'
                f'<div><div class="ledger-name"><h3 class="h3"><a href="{p.brand_url(b["id"])}">{esc(b["brand"])}</a></h3>'
                f'<span class="ledger-origin">{origin}</span></div>'
                f'<p class="ledger-tag">{esc(t(b.get("tagline"), lang))}</p></div>'
                f'<div class="ledger-focus">{protos(b.get("protocols"))}</div>'
                '<div class="ledger-count"></div>'
                '</article>')
        out += ('<section class="sec-tight"><div class="wrap">' + ruler(p.s("proto_brands_t", name=name), p.count(len(brands), "brand"))
                + '<div class="ledger">' + "".join(rows) + '</div></div></section>')

    if projs:
        out += ('<section class="sec-tight"><div class="wrap">' + ruler(p.s("proto_projects", name=name), p.count(len(projs), "project"))
                + '<div class="plates">' + "".join(plate(p, d, pj, i) for i, pj in enumerate(projs)) + '</div></div></section>')

    return out + latest(p, pid, name) + contact(p)


if __name__ == "__main__":
    for l in LANGS:
        print(l, len(protocols(l)), len(protocol(l, "knx")), "chars")
