"""Turn web exports into this memory book's photos.

Every export folder named <date>_<Event-name> becomes an event with id "event-name" (= content/<id>/_index.md).
Writes static/photos/<id>-{400,1000}.webp (ICC profile and metadata kept), <id>-2000.jpg (the export itself,
byte for byte: what the viewer shows at full size and what Save / Download all give), <id>-og.jpg (1200px, for
link previews) and data/photos.json (the manifest the hugo-photography theme reads), with each
photo's capture time, in the order it was taken.

Usage: python3 scripts/prepare.py [exports dir]      (default: ~/Pictures/Exports/memory-book-1)
Existing images are kept; delete one to regenerate it. Needs ImageMagick (magick) and exiftool.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "~/Pictures/Exports/memory-book-1").expanduser()
SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "static" / "photos"
SIZES = (400, 1000)          # WebP; the 2000px size is the export JPEG
OG = 1200


def run(*cmd: str) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def event_id(folder: str) -> str:
    return re.sub(r"^\d{4}-\d{2}-\d{2}_", "", folder).lower()   # 2026-12-12_Pilar-surprise-party -> pilar-surprise-party


OUT.mkdir(parents=True, exist_ok=True)
folders = sorted({p.parent for p in SRC.rglob("*.JPG") if not p.name.startswith("._")})
events = {}
for folder in folders:
    eid = event_id(folder.name)
    # capture times for the whole folder in one exiftool call
    taken = {Path(r["SourceFile"]).stem: r.get("DateTimeOriginal", "")
             for r in json.loads(run("exiftool", "-json", "-DateTimeOriginal", "-d", "%Y-%m-%dT%H:%M:%S", str(folder)))}
    photos = []
    for jpg in sorted(p for p in folder.glob("*.JPG") if not p.name.startswith("._")):
        name = jpg.stem                                      # DSC_1659
        pid = f"{eid}-{name}"                                # file names
        num = name.split("_")[-1]                            # 1659: the photo's page, /<event>/1659/
        w, h = map(int, run("magick", "identify", "-format", "%w %h", str(jpg)).split())
        color = run("magick", str(jpg), "-resize", "1x1!", "-format", "#%[hex:p{0,0}]", "info:")[:7]
        for s in SIZES:
            dest = OUT / f"{pid}-{s}.webp"
            if not dest.exists():
                run("magick", str(jpg), "-resize", f"{s}x{s}>", "-quality", "86", str(dest))
        full = OUT / f"{pid}-2000.jpg"
        if not full.exists():
            shutil.copy2(jpg, full)                          # untouched: keeps the export's metadata (copyright, no GPS)
        og = OUT / f"{pid}-og.jpg"
        if not og.exists():
            run("magick", str(jpg), "-resize", f"{OG}x{OG}>", "-quality", "82", str(og))
        ow, oh = (OG, round(h * OG / w)) if w >= h else (round(w * OG / h), OG)
        photos.append({"id": pid, "name": name, "num": num, "taken": taken.get(name, ""),
                       "w": w, "h": h, "color": color, "og": [ow, oh],
                       "hi": "jpg", "bytes": full.stat().st_size})
    photos.sort(key=lambda p: (p["taken"], p["name"]))
    events[eid] = {"photos": photos}
    print(f"{eid:24} {len(photos)} photos")

(SITE / "data").mkdir(exist_ok=True)
(SITE / "data" / "photos.json").write_text(json.dumps({"sizes": [*SIZES, 2000], "stories": events}, indent=1) + "\n")
print(f"{sum(len(e['photos']) for e in events.values())} photos in {len(events)} events")
