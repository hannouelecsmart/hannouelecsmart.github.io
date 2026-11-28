"""Stroke icons (24×24 viewBox, drawn with currentColor) shared by the build stages.
Same set as the design prototype (docs/redesign/proto.js)."""

ICONS = {
    "arrow": "<path d=\"M5 12h14M13 6l6 6-6 6\"/>",
    "chev": "<path d=\"m9 18 6-6-6-6\"/>",
    "search": "<circle cx=\"11\" cy=\"11\" r=\"7\"/><path d=\"m20 20-3.5-3.5\"/>",
    "quote": "<rect x=\"5\" y=\"4\" width=\"14\" height=\"17\" rx=\"2.5\"/><path d=\"M9 3h6v3H9z\"/><path d=\"M8.5 11h7M8.5 15h4.5\"/>",
    "menu": "<path d=\"M4 7h16M4 12h16M4 17h10\"/>",
    "x": "<path d=\"M6 6l12 12M18 6 6 18\"/>",
    "plus": "<path d=\"M12 5v14M5 12h14\"/>",
    "minus": "<path d=\"M5 12h14\"/>",
    "phone": "<path d=\"M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z\"/>",
    "mail": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"14\" rx=\"2\"/><path d=\"m3 7 9 6 9-6\"/>",
    "pin": "<path d=\"M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z\"/><circle cx=\"12\" cy=\"10\" r=\"2.5\"/>",
    "cal": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M16 3v4M8 3v4M3 11h18\"/>",
    "clock": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3 2\"/>",
    "file": "<path d=\"M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z\"/><path d=\"M14 3v5h5M9 13h6M9 17h4\"/>",
    "ext": "<path d=\"M14 4h6v6M20 4l-9 9\"/><path d=\"M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5\"/>",
    "check": "<path d=\"M20 6 9 17l-5-5\"/>",
    "play": "<path d=\"M7 4v16l13-8z\" fill=\"currentColor\"/>",
    "media": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"14\" rx=\"2\"/><circle cx=\"9\" cy=\"10\" r=\"2\"/><path d=\"m21 16-5-5-8 8\"/>",
    "filter": "<path d=\"M4 6h16M7 12h10M10 18h4\"/>",
    "bulb": "<path d=\"M9 18h6M10 21h4\"/><path d=\"M12 3a6 6 0 0 0-3.5 10.9c.6.4 1 1.1 1 1.8V16h5v-.3c0-.7.4-1.4 1-1.8A6 6 0 0 0 12 3z\"/>",
    "blinds": "<path d=\"M4 4h16M5 4v12M19 4v12M5 8h14M5 12h14M5 16h14M12 16v4\"/>",
    "thermo": "<path d=\"M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z\"/><path d=\"M12 9v7\"/>",
    "sconce": "<rect x=\"9\" y=\"8\" width=\"6\" height=\"8\" rx=\"1.5\"/><path d=\"M9.5 6 7.5 2.5M14.5 6l2-3.5M9.5 18l-2 3.5M14.5 18l2 3.5\"/>",
    "dinner": "<path d=\"M7 3v7a2 2 0 0 0 2 2h0a2 2 0 0 0 2-2V3M9 12v9\"/><path d=\"M17 21V3c-2 1.2-3 3.6-3 6.5V13h3\"/>",
    "movie": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"12\" rx=\"2\"/><path d=\"M8 21h8M12 17v4\"/><path d=\"m10.5 9 4 2-4 2z\"/>",
    "sleep": "<path d=\"M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z\"/>",
    "plan": "<path d=\"M3 3h18v18H3z\"/><path d=\"M3 10h8v11M11 14h10M15 3v4\"/>",
    "away": "<path d=\"M3 11 12 4l9 7\"/><path d=\"M5 10v10h14V10\"/><rect x=\"9.5\" y=\"13.5\" width=\"5\" height=\"4.5\" rx=\"1\"/><path d=\"M10.5 13.5V12a1.5 1.5 0 0 1 3 0v1.5\"/>",
    "villa": "<path d=\"M3 11 12 4l9 7\"/><path d=\"M5 10v10h14V10\"/><path d=\"M10 20v-6h4v6\"/>",
    "apartment": "<rect x=\"5\" y=\"3\" width=\"14\" height=\"18\" rx=\"1.5\"/><path d=\"M9 7h1M14 7h1M9 11h1M14 11h1M9 15h1M14 15h1M11 21v-3h2v3\"/>",
    "shop": "<path d=\"M4 9h16l-1.5-5h-13z\"/><path d=\"M5 9v11h14V9\"/><path d=\"M9 20v-6h6v6\"/>",
    "office": "<rect x=\"3\" y=\"7\" width=\"18\" height=\"13\" rx=\"2\"/><path d=\"M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18\"/>",
    "restaurant": "<path d=\"M7 3v8a2 2 0 0 0 2 2v8M11 3v8M15 3c2 2 2.5 6 0 9v9\"/>",
    "farm": "<path d=\"M12 21c-4-3-7-6.5-7-11a7 7 0 0 1 14 0c0 4.5-3 8-7 11z\"/><path d=\"M12 21V10\"/><path d=\"m12 14 3-3M12 12 9 9\"/>",
    "instagram": "<rect x=\"3\" y=\"3\" width=\"18\" height=\"18\" rx=\"5\"/><circle cx=\"12\" cy=\"12\" r=\"4\"/><path d=\"M17 7h.01\"/>",
    "other": "<circle cx=\"6\" cy=\"12\" r=\"1.5\"/><circle cx=\"12\" cy=\"12\" r=\"1.5\"/><circle cx=\"18\" cy=\"12\" r=\"1.5\"/>",
    "smart_home": "<path d=\"M3 11 12 4l9 7\"/><path d=\"M5 10v10h14V10\"/><path d=\"M9.5 15.5a3.5 3.5 0 0 1 5 0M8 13.5a5.7 5.7 0 0 1 8 0\"/>",
    "electrical": "<path d=\"M13 2 4 14h7l-1 8 9-12h-7z\"/>",
    "cameras": "<path d=\"M3 7h12l4 3v4l-4 3H3z\"/><circle cx=\"9\" cy=\"12\" r=\"2.5\"/><path d=\"M19 10.5 22 9v6l-3-1.5\"/>",
    "network": "<path d=\"M5 12.55a11 11 0 0 1 14 0M1.42 9a16 16 0 0 1 21.16 0M8.53 16.11a6 6 0 0 1 6.95 0\"/><path d=\"M12 20h.01\"/>",
}

WA_ICON = "<svg viewBox=\"0 0 24 24\" fill=\"currentColor\" aria-hidden=\"true\"><path d=\"M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.17-3.48-8.41z\"/></svg>"


def ic(name: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{c}>' + ICONS[name] + '</svg>')
