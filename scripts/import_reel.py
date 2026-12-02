#!/usr/bin/env python3
"""
Turn one of the owner's Instagram reels into the media of a project.

Step 1 — download, encode for the web, and show the candidate photos:

    python scripts/import_reel.py fetch <instagram-reel-url> <project-slug>

  - downloads the reel (yt-dlp) into .tmp_reels/<slug>/ (git-ignored work folder)
  - writes assets/reels/<slug>.mp4 (720x1280, H.264 baseline, AAC, faststart, ~1 Mb/s)
  - takes 2 frames per second and keeps the sharpest ones, spread over the video,
    in a numbered contact sheet: .tmp_reels/<slug>/candidates.jpg
  - prints the caption (the project's story) and the post date

Step 2 — after looking at the sheet, keep the frames you want, in gallery order
(the first one is also the cover and the reel's poster):

    python scripts/import_reel.py pick <project-slug> 21:cover 16:knx-panel 110:access-points

  - writes assets/projects/<slug>/<name>.webp (1080x1920) for each frame
  - writes assets/reels/<slug>-poster.webp from the first frame

Pick frames without faces or readable screens (laptops, apps, IP addresses).
Then write data/projects/<slug>.json (see /project) and run build_all.py.

Needs:  pip install yt-dlp imageio-ffmpeg   (imageio-ffmpeg brings its own ffmpeg)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / ".tmp_reels"          # git-ignored (.tmp_*/)
REELS = ROOT / "assets" / "reels"
PROJECTS = ROOT / "assets" / "projects"
FPS = 2            # frames sampled per second
KEEP = 18          # frames shown on the contact sheet


def ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("Install the tools first:  pip install yt-dlp imageio-ffmpeg")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"Failed: {' '.join(map(str, cmd[:3]))} …\n{r.stderr[-1500:]}")
    return r


def fetch(url: str, slug: str) -> None:
    from PIL import Image, ImageDraw, ImageFilter, ImageStat
    ff = ffmpeg()
    work = WORK / slug
    frames = work / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    src = work / "reel.mp4"

    print("Downloading the reel...")
    run([sys.executable, "-m", "yt_dlp", "--ffmpeg-location", ff, "-f", "bv*+ba/b",
         "--merge-output-format", "mp4", "--write-info-json", "-o", str(work / "reel.%(ext)s"),
         "--force-overwrites", url])

    info = work / "reel.info.json"
    if info.is_file():
        meta = json.loads(info.read_text(encoding="utf-8"))
        d = str(meta.get("upload_date") or "")
        print(f"\nPosted: {d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else "\nPosted: ?")
        print("Caption:\n" + (meta.get("description") or "(none)") + "\n")

    print("Encoding for the web...")
    REELS.mkdir(parents=True, exist_ok=True)
    out = REELS / f"{slug}.mp4"
    run([ff, "-loglevel", "error", "-y", "-i", str(src), "-vf", "scale=720:1280",
         "-c:v", "libx264", "-profile:v", "baseline", "-preset", "slow", "-crf", "30",
         "-maxrate", "1100k", "-bufsize", "2200k", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out)])
    print(f"  {out.relative_to(ROOT)}  ({out.stat().st_size / 1e6:.1f} MB)")

    print("Choosing sharp frames...")
    for f in frames.glob("*.jpg"):
        f.unlink()
    run([ff, "-loglevel", "error", "-y", "-i", str(src), "-vf", f"fps={FPS}", "-q:v", "2",
         str(frames / "%03d.jpg")])
    files = sorted(frames.glob("*.jpg"))
    score = {}
    for f in files:
        im = Image.open(f).convert("L").resize((360, 640))
        score[int(f.stem)] = ImageStat.Stat(im.filter(ImageFilter.FIND_EDGES)).var[0]
    # the sharpest frame of each equal slice of the video, so the sheet covers all of it
    n = len(files)
    picks = []
    for k in range(KEEP):
        part = [i for i in score if k * n // KEEP < i <= (k + 1) * n // KEEP]
        if part:
            picks.append(max(part, key=score.get))

    w, h, cols = 240, 427, 6
    rows = -(-len(picks) // cols)
    sheet = Image.new("RGB", (w * cols, h * rows), "white")
    draw = ImageDraw.Draw(sheet)
    for j, i in enumerate(picks):
        x, y = (j % cols) * w, (j // cols) * h
        sheet.paste(Image.open(frames / f"{i:03d}.jpg").resize((w, h)), (x, y))
        draw.rectangle([x, y, x + 58, y + 26], fill="black")
        draw.text((x + 6, y + 6), f"{i}", fill="white")
    sheet.save(work / "candidates.jpg", quality=85)
    print(f"  {(work / 'candidates.jpg').relative_to(ROOT)}  (frame numbers top-left)")
    print(f"\nNext: python scripts/import_reel.py pick {slug} <n>:cover <n>:<name> ...")


def pick(slug: str, choices: list) -> None:
    from PIL import Image
    frames = WORK / slug / "frames"
    if not frames.is_dir():
        sys.exit(f"Run 'fetch' for {slug} first.")
    dest = PROJECTS / slug
    dest.mkdir(parents=True, exist_ok=True)
    for k, c in enumerate(choices):
        num, _, name = c.partition(":")
        f = frames / f"{int(num):03d}.jpg"
        if not f.is_file() or not name:
            sys.exit(f"Bad choice {c!r}: use <frame-number>:<kebab-name>, e.g. 21:cover")
        im = Image.open(f).convert("RGB")
        im.resize((1080, 1920), Image.LANCZOS).save(dest / f"{name}.webp", "WEBP", quality=80, method=6)
        print(f"  {(dest / f'{name}.webp').relative_to(ROOT)}")
        if k == 0:
            poster = REELS / f"{slug}-poster.webp"
            im.resize((720, 1280), Image.LANCZOS).save(poster, "WEBP", quality=78, method=6)
            print(f"  {poster.relative_to(ROOT)}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # Arabic captions on Windows
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("fetch")
    a.add_argument("url")
    a.add_argument("slug")
    b = sub.add_parser("pick")
    b.add_argument("slug")
    b.add_argument("choices", nargs="+")
    args = ap.parse_args()
    if args.cmd == "fetch":
        fetch(args.url, args.slug)
    else:
        pick(args.slug, args.choices)


if __name__ == "__main__":
    main()
