#!/usr/bin/env python3
"""
Build the product catalog end-to-end:

  1. Read every data/products/*.json.
  2. Write data/products_index.json (lean listing index).
  3. Generate static SEO HTML pages in products/, fr/products/, ar/products/
     with full meta tags, hreflang, og:locale, Product + BreadcrumbList JSON-LD
     (no ratings, no offers), and <h1>/<p> fallback in <noscript>.
  4. Inject an ItemList JSON-LD into products.html (EN/FR/AR) for catalog
     rich results.
  5. Write the final authoritative sitemap.xml (static pages + products +
     projects, reading data/projects_index.json for project URLs).

Historically this file shelled out to scripts/generate_static_seo.py via
subprocess; that script has been folded in here so the whole pipeline runs
in a single Python process with shared helpers from _lib.

Usage:
    python scripts/build_products.py
"""

from __future__ import annotations

import glob
import html as html_module
import json
import re

import _lib
import build_images
import validate
from _lib import HOST, LANGS, OG_LOCALES, ROOT, t, make_meta_description, write_sitemap

PRODUCTS_DIR = ROOT / "data" / "products"
INDEX_PATH = ROOT / "data" / "products_index.json"
TEMPLATE_PATH = ROOT / "product.html"


# ---------------- Index build ----------------

def build_index(manifest):
    """manifest: {product id: [image descriptor, ...]} from build_images.build()."""
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    # Sorted so the index is identical on every OS (glob order is not).
    product_files = sorted(glob.glob(str(PRODUCTS_DIR / "*.json")))
    products_index = []
    taxonomy = _lib.load_taxonomy()

    # Every file was checked by validate.ensure() in main(): readable, values
    # from data/taxonomy.json, brand has a file, images exist.
    for pf in product_files:
        with open(pf, "r", encoding="utf-8") as f:
            data = json.load(f)

        index_entry = {
            "id": data.get("id"),
            "brand": data.get("brand"),
            "technology": data.get("technology", []),
            "product_type": data.get("product_type", ""),
            "installation": data.get("installation", ""),
            "title": data.get("title", {}),
            "short_description": data.get("short_description", {}),
            # Derived, never stored in the product file: type -> category.
            "category": taxonomy.category_of(data.get("product_type", "")),
        }
        # A device that also serves other types (also_types) is listed under their categories too;
        # its own type and category stay first and are the ones shown on its card and page.
        types = [data.get("product_type", "")] + list(data.get("also_types") or [])
        cats = list(dict.fromkeys(taxonomy.category_of(x) for x in types))
        if len(types) > 1:
            index_entry["types"] = types
            index_entry["categories"] = cats
        # Primary image as a descriptor {src, srcset, width, height}; the
        # gallery stays in data/product_images.json so this index stays lean.
        descs = manifest.get(data.get("id")) or []
        if descs:
            index_entry["image"] = descs[0]
        products_index.append(index_entry)
        print(f"  Added {data.get('id')} to index.")

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(products_index, f, indent=2, ensure_ascii=False)

    print(f"\n[1/3] Successfully built index with {len(products_index)} products.")
    return len(products_index)


# ---------------- JSON-LD builders ----------------

def build_json_ld(product, lang, manifest):
    """Build JSON-LD structured data for a single product page."""
    title = t(product.get("title"), lang)
    desc = t(product.get("description"), lang) or t(product.get("short_description"), lang)
    pid = product.get("id", "")
    descs = manifest.get(pid) or []
    image_url = HOST + build_images.largest_url(descs[0]) if descs else ""

    # Issue 9 fix: use correct language prefix in URL
    prefix = "" if lang == "en" else f"/{lang}"

    ld = {
        "@context": "https://schema.org",
        # Thing, not Product: Google rejects a Product without offers/review/aggregateRating, and this
        # catalogue has no prices and no reviews of its own. No rating is written here.
        "@type": "Thing",
        "name": title,
        "description": desc,
        "identifier": pid,
        "url": f"{HOST}{prefix}/products/{pid}.html",
    }
    if image_url:
        ld["image"] = image_url

    return json.dumps(ld, ensure_ascii=False)


# ---------------- Per-product HTML generation ----------------

def generate_product_html(template_html, product, lang, manifest):
    """
    Generate a static HTML page for a product in a specific language.
    Injects:
      - <title>
      - meta description
      - og:title, og:description, og:image, og:url
      - twitter:title, twitter:description, twitter:image
      - canonical + hreflang (incl. x-default)
      - JSON-LD structured data
      - og:locale
      - robots index,follow (override template noindex)
      - H1 in noscript for crawlers
    """
    pid = product.get("id", "")
    title = t(product.get("title"), lang)
    brand = product.get("brand", "")
    desc_text = make_meta_description(product, lang)
    # Share card: 1200x630 JPG made by build_images.py (og:image:width/height
    # in product.html match it).
    og_path = build_images.og_url("products", pid)
    image_url = HOST + og_path if og_path else f"{HOST}/assets/android-chrome-512x512.png"

    page_title = _lib.page_title(title, lang, brand)

    # Escape for HTML attributes
    safe_title = html_module.escape(page_title, quote=True)
    safe_desc = html_module.escape(desc_text, quote=True)

    out = _lib.set_html_lang_dir(template_html, lang)

    # <title>
    out = re.sub(
        r"<title[^>]*>.*?</title>",
        f"<title>{safe_title}</title>",
        out, flags=re.S, count=1
    )

    # meta description
    out = re.sub(
        r'<meta\s+name="description"[^>]*>',
        f'<meta name="description" content="{safe_desc}" />',
        out, count=1
    )

    # Issue 2 fix: override robots to index,follow for generated product pages
    out = re.sub(
        r'<meta\s+name="robots"[^>]*>',
        '<meta name="robots" content="index, follow" />',
        out, count=1
    )

    # Canonical
    prefix = "" if lang == "en" else f"/{lang}"
    canonical_url = f"{HOST}{prefix}/products/{pid}.html"
    out = re.sub(
        r'<link\s+rel="canonical"[^>]*>',
        f'<link rel="canonical" href="{canonical_url}" />',
        out, count=1
    )

    # hreflang alternates (incl. x-default)
    en_url = f"{HOST}/products/{pid}.html"
    fr_url = f"{HOST}/fr/products/{pid}.html"
    ar_url = f"{HOST}/ar/products/{pid}.html"

    out = re.sub(
        r'<link\s+rel="alternate"\s+hreflang="en"[^>]*/?>',
        f'<link rel="alternate" hreflang="en" href="{en_url}" />',
        out, count=1
    )
    out = re.sub(
        r'<link\s+rel="alternate"\s+hreflang="fr"[^>]*/?>',
        f'<link rel="alternate" hreflang="fr" href="{fr_url}" />',
        out, count=1
    )
    out = re.sub(
        r'<link\s+rel="alternate"\s+hreflang="ar"[^>]*/?>',
        f'<link rel="alternate" hreflang="ar" href="{ar_url}" />',
        out, count=1
    )

    # Issue 4 fix: add x-default hreflang (points to EN)
    # First remove any old x-default from the template to prevent duplicates
    out = re.sub(
        r'\s*<link\s+rel="alternate"\s+hreflang="x-default"[^>]*/?>',
        '', out
    )
    xdefault_link = f'<link rel="alternate" hreflang="x-default" href="{en_url}" />'
    out = out.replace(
        f'<link rel="alternate" hreflang="ar" href="{ar_url}" />',
        f'<link rel="alternate" hreflang="ar" href="{ar_url}" />\n    {xdefault_link}',
        1
    )

    # OG tags
    out = re.sub(
        r'<meta\s+property="og:title"[^>]*>',
        f'<meta property="og:title" content="{safe_title}" />',
        out, count=1
    )
    out = re.sub(
        r'<meta\s+property="og:description"[^>]*>',
        f'<meta property="og:description" content="{safe_desc}" />',
        out, count=1
    )
    out = re.sub(
        r'<meta\s+property="og:url"[^>]*>',
        f'<meta property="og:url" content="{canonical_url}" />',
        out, count=1
    )
    out = re.sub(
        r'<meta\s+property="og:image"[^>]*>',
        f'<meta property="og:image" content="{image_url}" />',
        out, count=1
    )

    # Twitter tags
    out = re.sub(
        r'<meta\s+name="twitter:title"[^>]*>',
        f'<meta name="twitter:title" content="{safe_title}" />',
        out, count=1
    )
    out = re.sub(
        r'<meta\s+name="twitter:description"[^>]*>',
        f'<meta name="twitter:description" content="{safe_desc}" />',
        out, count=1
    )
    out = re.sub(
        r'<meta\s+name="twitter:image"[^>]*>',
        f'<meta name="twitter:image" content="{image_url}" />',
        out, count=1
    )

    # Device JSON-LD (no ratings, no offers)
    json_ld = build_json_ld(product, lang, manifest)
    ld_script = f'<script type="application/ld+json" id="product-jsonld">{json_ld}</script>'

    # BreadcrumbList JSON-LD
    products_label = {"en": "Products", "fr": "Produits", "ar": "\u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a"}[lang]
    home_url = f"{HOST}{prefix}/"
    products_url = f"{HOST}{prefix}/products.html"
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "HannouElecSmart", "item": home_url},
            {"@type": "ListItem", "position": 2, "name": products_label, "item": products_url},
            {"@type": "ListItem", "position": 3, "name": title, "item": canonical_url},
        ],
    }
    bc_script = f'<script type="application/ld+json" id="breadcrumb-jsonld">{json.dumps(breadcrumb, ensure_ascii=False)}</script>'

    # og:locale tags
    og_locale = OG_LOCALES[lang]
    alt_locales = "".join(
        f'\n  <meta property="og:locale:alternate" content="{OG_LOCALES[l]}" />'
        for l in LANGS if l != lang
    )
    locale_tags = f'<meta property="og:locale" content="{og_locale}" />{alt_locales}'

    inject = f"  {locale_tags}\n  {ld_script}\n  {bc_script}\n  </head>"
    out = out.replace("</head>", inject, 1)

    # Issue 10 fix: add H1 in noscript for crawlers
    safe_h1 = html_module.escape(title)
    out = out.replace(
        '<p>HannouElecSmart - Smart Home Solutions</p>',
        f'<h1>{safe_h1}</h1>\n      <p>HannouElecSmart - Smart Home Solutions</p>',
        1
    )

    return out


# ---------------- ItemList injection into products.html ----------------

def inject_products_page_jsonld(all_products):
    """Issue 8 fix: Inject ItemList JSON-LD into products.html for each language."""
    for lang in LANGS:
        prefix = "" if lang == "en" else f"/{lang}"
        page_path = ROOT / "products.html" if lang == "en" else ROOT / lang / "products.html"

        if not page_path.exists():
            continue

        items = []
        for i, product in enumerate(all_products, 1):
            pid = product.get("id", "")
            title = t(product.get("title"), lang)
            items.append({
                "@type": "ListItem",
                "position": i,
                "url": f"{HOST}{prefix}/products/{pid}.html",
                "name": title
            })

        ld = {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": {"en": "Products", "fr": "Produits", "ar": "\u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a"}[lang],
            "numberOfItems": len(items),
            "itemListElement": items
        }

        html = page_path.read_text(encoding="utf-8")
        ld_script = f'<script type="application/ld+json" id="itemlist-jsonld">{json.dumps(ld, ensure_ascii=False)}</script>'

        # Remove old injected ItemList if present (for re-runs)
        html = re.sub(
            r'^[ \t]*<script type="application/ld\+json" id="itemlist-jsonld">.*?</script>[ \t]*(?:\r?\n)?',
            '', html, flags=re.S | re.M
        )

        html = html.replace("</head>", f"  {ld_script}\n  </head>", 1)
        page_path.write_text(html, encoding="utf-8")
        print(f"  Injected ItemList JSON-LD into {page_path.relative_to(ROOT)}")


# ---------------- Sitemap ----------------
# Sitemap writing is delegated to _lib.write_sitemap(), which is idempotent
# and reads product/project indexes from disk. No local generator needed.


# ---------------- Entry point ----------------

def generate_static_pages(manifest):
    """Render per-product HTML, inject ItemList, write sitemap."""
    if not TEMPLATE_PATH.exists():
        print(f"ERROR: Template {TEMPLATE_PATH} not found!")
        return False

    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")

    product_files = sorted(glob.glob(str(PRODUCTS_DIR / "*.json")))
    if not product_files:
        print("No product files found.")
        return False

    all_product_ids = []
    products = []

    for pf in product_files:
        with open(pf, "r", encoding="utf-8") as f:
            data = json.load(f)
        products.append(data)
        all_product_ids.append(data.get("id"))

    print(f"Found {len(products)} products.")

    for product in products:
        pid = product.get("id")
        for lang in LANGS:
            out_dir = ROOT / "products" if lang == "en" else ROOT / lang / "products"
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{pid}.html"
            page_html = generate_product_html(template_html, product, lang, manifest)
            out_path.write_text(page_html, encoding="utf-8")
            print(f"  OK {out_path.relative_to(ROOT)}")

    for page in _lib.remove_orphan_pages("products", all_product_ids):
        print(f"  Removed {page} (its product file is gone)")

    inject_products_page_jsonld(products)

    write_sitemap()
    print(f"\nOK Wrote sitemap.xml (complete — static + products + projects).")

    return True


def main():
    print("=== Building Product Catalog ===\n")
    validate.ensure()
    # Images first: it validates every product's "images" list and returns
    # the descriptors the index and the pages need (fast when nothing changed).
    manifest = build_images.build()
    count = build_index(manifest)

    if count == 0:
        print("\nNo products found. Nothing to generate.")
        return

    print("\n[2/3] Generating static SEO pages...")
    ok = generate_static_pages(manifest)

    if ok:
        print("\n=== All done! Index + SEO pages + Sitemap ready. ===")
    else:
        print("\n=== Index built, but SEO generation had issues. ===")


if __name__ == "__main__":
    main()
