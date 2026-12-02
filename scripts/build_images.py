#!/usr/bin/env python3
"""
Image pipeline: turn the originals in media/ into the files the site serves.

  project "cover"        ->  assets/og/projects/<slug>.jpg      1200x630 share card
  media/site/<file>      ->  assets/<file>                      homepage / 404 media (SITE_MEDIA)
  media/site/<video>     ->  assets/<video> + poster .webp      homepage video (SITE_VIDEO, ffmpeg)

Nothing under assets/og/ is edited by hand: the build deletes any file there
that no project uses any more.

Incremental: scripts/state/images.json remembers each source's sha1 and the
settings used. Unchanged sources are skipped, so a rebuild with no image
change rewrites nothing (and a newer Pillow cannot cause churn).

Usage:
    python scripts/build_images.py
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageOps

from _lib import ROOT, STATE_DIR

MEDIA_SITE = ROOT / "media" / "site"
OUT_OG = ROOT / "assets" / "og"
STATE_PATH = STATE_DIR / "images.json"

OG_SIZE = (1200, 630)
OG_QUALITY = 85

# Decorative media used by the homepage bundle, project galleries and 404.
# served name in assets/ -> (max width, WebP quality). Source: media/site/<name>.
SITE_MEDIA = {
    "logo-mark.webp": (168, 90),             # header + footer logo mark (green "h" house), shown at 40px
    "logo-word.webp": (760, 90),             # header + footer wordmark "hannouelecsmart", shown 26px high
}

# Homepage video, re-encoded with ffmpeg (H.264, no audio track, +faststart;
# aq-mode 3 keeps detail in its dark scenes) plus a poster frame. The poster
# is what a phone that blocks autoplay (iPhone Low Power Mode) shows, so it is
# taken from the opening scene, not frame 0 (a black fade-in). Source:
# media/site/<name>. The homepage <video> is written by scripts/build_home.py
# (VIDEO, POSTER, width/height) — update it there if the video's shape changes.
# ffmpeg is needed only when the source or these settings change.
SITE_VIDEO = {
    # a villa with intercom, lighting and wall panels (Zennio's home film, sound removed)
    "home-film.mp4": {"max_w": 1280, "crf": 28, "aq_mode": 3,
                      "poster": "home-film-poster.webp", "poster_at": 1.0},
}

# Bump when the encoding logic changes so every output is rebuilt once.
PIPELINE_VERSION = 1


# ---------------- small helpers ----------------

def _sha1(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def _settings_key(*parts) -> str:
    return hashlib.sha1(json.dumps([PIPELINE_VERSION, *parts]).encode()).hexdigest()[:12]


def _url(path: Path) -> str:
    return "/" + path.relative_to(ROOT).as_posix()


def _load_state() -> dict:
    try:
        state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return state if isinstance(state, dict) else {}
    except Exception:
        return {}


def _write_if_changed(path: Path, text: str) -> None:
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _open(path: Path) -> Image.Image:
    """Open an original as RGB or RGBA, upright, alpha dropped when unused."""
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    if im.mode == "P":
        im = im.convert("RGBA" if "transparency" in im.info else "RGB")
    elif im.mode in ("LA", "La", "RGBa", "PA"):
        im = im.convert("RGBA")
    elif im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    if im.mode == "RGBA" and im.getchannel("A").getextrema()[0] == 255:
        im = im.convert("RGB")
    return im


def _resize(im: Image.Image, width: int) -> Image.Image:
    if width >= im.width:
        return im
    height = max(1, round(im.height * width / im.width))
    return im.resize((width, height), Image.LANCZOS)  # premultiplied for RGBA


def _save_webp(im: Image.Image, path: Path, quality: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "WEBP", quality=quality, method=6)


def _og_photo(im: Image.Image) -> Image.Image:
    """Photo filling the card, centre-cropped."""
    return ImageOps.fit(im.convert("RGB"), OG_SIZE, Image.LANCZOS, centering=(0.5, 0.5))


def _ffmpeg() -> str:
    """ffmpeg executable: $FFMPEG, PATH, or where `winget install Gyan.FFmpeg`
    puts it (a shell opened before the install does not see the new PATH)."""
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if exe:
        return exe
    winget = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet"
    found = sorted(winget.glob("Links/ffmpeg.exe")) + sorted(winget.glob("Packages/Gyan.FFmpeg*/*/bin/ffmpeg.exe"))
    return str(found[-1]) if found else ""


def _encode_video(exe: str, src: Path, out: Path, poster: Path, cfg: dict) -> list:
    """H.264 MP4 without audio, at most cfg max_w wide, moov atom first so it
    starts playing while downloading; bitexact so a re-encode is stable.
    Returns [width, height] of the result."""
    tmp_video = out.with_name(out.stem + ".tmp.mp4")
    tmp_frame = poster.with_name(poster.stem + ".tmp.png")
    scale = f"scale='min({cfg['max_w']},iw)':-2:flags=lanczos,format=yuv420p"
    run = lambda args: subprocess.run([exe, "-hide_banner", "-v", "error", "-y", *args], check=True)
    try:
        run(["-i", str(src), "-map", "0:v:0", "-an", "-sn", "-dn", "-vf", scale,
             "-c:v", "libx264", "-preset", "slow", "-crf", str(cfg["crf"]),
             "-aq-mode", str(cfg["aq_mode"]), "-profile:v", "high", "-movflags", "+faststart", "-map_metadata", "-1",
             "-fflags", "+bitexact", "-flags:v", "+bitexact", str(tmp_video)])
        run(["-ss", str(cfg["poster_at"]), "-i", str(tmp_video), "-frames:v", "1", str(tmp_frame)])
        frame = Image.open(tmp_frame)
        frame.load()
        _save_webp(frame.convert("RGB"), poster, 78)
        os.replace(tmp_video, out)
        return [frame.width, frame.height]
    finally:
        for f in (tmp_video, tmp_frame):
            if f.exists():
                f.unlink()


def _save_jpg(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(path, "JPEG", quality=OG_QUALITY, optimize=True, progressive=True)


# ---------------- the build ----------------

class Pipeline:
    def __init__(self):
        self.old_state = _load_state()
        self.state = {}
        self.expected = set()      # every generated file this run stands behind
        self.made = 0
        self.kept = 0
        self.warnings = []

    def _fresh(self, key: str, fingerprint: str, outputs: list) -> bool:
        prev = self.old_state.get(key)
        return (
            isinstance(prev, dict)
            and prev.get("fp") == fingerprint
            and all((ROOT / o).exists() for o in outputs)
        )

    # -- share cards --
    def og(self, key: str, src: Path, out: Path, kind: str) -> str:
        fp = f"{_sha1(src)}:{_settings_key(OG_SIZE, OG_QUALITY, kind)}"
        rel = out.relative_to(ROOT).as_posix()
        if not self._fresh(key, fp, [rel]):
            _save_jpg(_og_photo(_open(src)), out)
            self.made += 1
        else:
            self.kept += 1
        self.state[key] = {"fp": fp, "out": rel}
        self.expected.add(rel)
        return _url(out)

    # -- homepage / 404 media --
    def site_media(self) -> None:
        for name, (max_w, quality) in SITE_MEDIA.items():
            src = MEDIA_SITE / name
            if not src.exists():
                self.warnings.append(f"media/site/{name} is missing (SITE_MEDIA in build_images.py)")
                continue
            key = f"site/{name}"
            out = ROOT / "assets" / name
            fp = f"{_sha1(src)}:{_settings_key(max_w, quality)}"
            if not self._fresh(key, fp, [out.relative_to(ROOT).as_posix()]):
                _save_webp(_resize(_open(src), max_w), out, quality)
                self.made += 1
            else:
                self.kept += 1
            self.state[key] = {"fp": fp}

    # -- homepage video + poster --
    def site_video(self) -> None:
        for name, cfg in SITE_VIDEO.items():
            src = MEDIA_SITE / name
            if not src.exists():
                self.warnings.append(f"media/site/{name} is missing (SITE_VIDEO in build_images.py)")
                continue
            key = f"site/{name}"
            out = ROOT / "assets" / name
            poster = ROOT / "assets" / cfg["poster"]
            outputs = [out.relative_to(ROOT).as_posix(), poster.relative_to(ROOT).as_posix()]
            fp = f"{_sha1(src)}:{_settings_key(cfg)}"
            if self._fresh(key, fp, outputs):
                self.kept += 1
                self.state[key] = self.old_state[key]
                continue
            exe = _ffmpeg()
            if not exe:
                self.warnings.append(
                    f"media/site/{name} changed but ffmpeg is not installed "
                    f"(winget install Gyan.FFmpeg) — assets/{name} left as it was"
                )
                if key in self.old_state:
                    self.state[key] = self.old_state[key]   # retry on the next build
                continue
            size = _encode_video(exe, src, out, poster, cfg)
            self.state[key] = {"fp": fp, "size": size}
            self.made += 1

    def clean_orphans(self) -> list:
        removed = []
        if OUT_OG.exists():
            for f in sorted(OUT_OG.rglob("*")):
                rel = f.relative_to(ROOT).as_posix()
                if f.is_file() and rel not in self.expected:
                    f.unlink()
                    removed.append(rel)
        return removed

    def save_state(self) -> None:
        text = json.dumps(self.state, indent=1, sort_keys=True) + "\n"
        _write_if_changed(STATE_PATH, text)


def build() -> None:
    """Run the whole pipeline."""
    p = Pipeline()
    for pf in sorted((ROOT / "data" / "projects").glob("*.json")):
        try:
            data = json.loads(pf.read_text(encoding="utf-8"))
        except Exception:
            continue  # build_projects.py reports invalid project files
        cover = data.get("cover")
        slug = data.get("id") or pf.stem
        if isinstance(cover, str) and cover.startswith("/"):
            src = ROOT / cover.lstrip("/")
            if src.name in SITE_MEDIA:          # read the original, not the served copy
                src = MEDIA_SITE / src.name
            if src.is_file():
                p.og(f"og/projects/{slug}", src, OUT_OG / "projects" / f"{slug}.jpg", "photo")
            else:
                p.warnings.append(f"projects/{pf.name}: cover {cover} not found, no share image")

    p.site_media()
    p.site_video()
    removed = p.clean_orphans()
    p.save_state()

    print(f"  Images: {p.made} generated, {p.kept} unchanged, {len(removed)} orphan file(s) removed.")
    for r in removed:
        print(f"    removed {r}")
    for w in p.warnings:
        print(f"  WARNING: {w}")


def og_url(kind: str, ident: str) -> str:
    """Public path of a share card written by build(); '' if there is none."""
    path = OUT_OG / kind / f"{ident}.jpg"
    return _url(path) if path.exists() else ""


def main():
    print("=== Building images ===\n")
    build()


if __name__ == "__main__":
    main()
