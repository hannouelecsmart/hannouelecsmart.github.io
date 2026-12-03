"""Everything about the owner of this site, in one place. Run scripts/build_all.py after a change."""

NAME = "hannouelecsmart"
HOST = "https://hannouelecsmart.com"   # live on GitHub Pages (CNAME) since 2026-11-29; also in the root *.html heads
DRAFT = False                          # launched 2026-12-02. True: every page is noindex and robots.txt blocks crawlers. See docs/LAUNCH.md

PLANNER = True                        # neutral guide + planner (nothing sold here); change it with scripts/set_mode.py, not by hand

# Empty = that contact line is not shown. With WHATSAPP empty, WhatsApp buttons let the visitor pick a contact.
PHONE_TEL = ""      # "+9715XXXXXXXX"
PHONE_TXT = ""      # "+971 5X XXX XXXX"
WHATSAPP = "971501183165"       # "9715XXXXXXXX" — digits only; the build copies it into assets/site-core.js
EMAIL = ""
INSTAGRAM = "ahmedhannou"      # account name without @
if PLANNER:                             # planner mode: consultation by WhatsApp and Instagram only
    PHONE_TEL = PHONE_TXT = EMAIL = ""

# Consultation buttons: shown when filled; in the draft also while empty, so they can be seen
SHOW_WA = bool(WHATSAPP) or (PLANNER and DRAFT)
SHOW_IG = bool(INSTAGRAM) or (PLANNER and DRAFT)

# Filled only with real values; shown on the legal pages when present.
LEGAL = {"trade_name": "", "licence_no": "", "licensing_authority": "", "address": "", "trn": ""}
