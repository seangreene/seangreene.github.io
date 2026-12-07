"""
Shrink the portfolio thumbnails in assets/images/thumbs/ for the web.

Run from the repo root on your own computer (needs Pillow: pip install pillow):
    python3 _workspace/optimize_thumbs.py            # optimize
    python3 _workspace/optimize_thumbs.py --dry-run  # only show what it would do

For each image used on an `image:` line in _data/meta.aml:
- Leaves it alone if it's already 1200px wide or less and under 300 KB.
- Otherwise resizes it to 1200px wide (cards show at most ~520px, so this
  covers high-resolution screens) and saves whichever is smaller:
    * a JPG at quality 82 (maps with terrain, photos, screenshots), or
    * a 256-color PNG (flat graphics: charts, line maps, illustrations).
  Images with real transparency always stay PNG.
- Moves the original to _workspace/thumb-originals/ (not deployed, and in
  .gitignore), so nothing is lost.
- Updates the `image:` line in meta.aml when the file extension changes.
"""
import io
import os
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
THUMBS = ROOT / "assets" / "images" / "thumbs"
ORIGINALS = ROOT / "_workspace" / "thumb-originals"
META = ROOT / "_data" / "meta.aml"

MAX_WIDTH = 1200
SMALL_ENOUGH = 300_000  # bytes
JPG_QUALITY = 82


def has_real_transparency(im):
    if im.mode not in ("RGBA", "LA") and not (im.mode == "P" and "transparency" in im.info):
        return False
    alpha = im.convert("RGBA").getchannel("A")
    return alpha.getextrema()[0] < 250


def encode_jpg(im):
    buf = io.BytesIO()
    im.convert("RGB").save(buf, "JPEG", quality=JPG_QUALITY, optimize=True, progressive=True)
    return buf.getvalue()


def encode_png256(im, keep_alpha):
    mode = "RGBA" if keep_alpha else "RGB"
    method = Image.Quantize.FASTOCTREE if keep_alpha else Image.Quantize.MEDIANCUT
    q = im.convert(mode).quantize(colors=256, method=method, dither=Image.Dither.FLOYDSTEINBERG)
    buf = io.BytesIO()
    q.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def free_path(folder, name):
    """A path in folder that doesn't overwrite an existing file."""
    path = folder / name
    stem, ext = os.path.splitext(name)
    n = 2
    while path.exists():
        path = folder / f"{stem}-{n}{ext}"
        n += 1
    return path


def main(dry_run=False):
    meta = META.read_text()
    names = sorted(set(re.findall(r"^image:\s*(\S+)", meta, re.M)))
    renames = {}
    before = after = 0

    for name in names:
        src = THUMBS / name
        if not src.exists():
            print(f"missing  {name}")
            continue
        size0 = src.stat().st_size
        before += size0
        im = Image.open(src)
        im.load()
        w, h = im.size

        if w <= MAX_WIDTH and size0 < SMALL_ENOUGH:
            after += size0
            print(f"ok       {name} ({w}px, {size0 // 1000} KB)")
            continue

        if w > MAX_WIDTH:
            im = im.resize((MAX_WIDTH, round(h * MAX_WIDTH / w)), Image.LANCZOS)

        stem = os.path.splitext(name)[0]
        if has_real_transparency(im):
            data, ext = encode_png256(im, keep_alpha=True), ".png"
        else:
            jpg, png = encode_jpg(im), encode_png256(im, keep_alpha=False)
            data, ext = (png, ".png") if len(png) <= len(jpg) else (jpg, ".jpg")

        new_name = stem + ext
        print(f"{'would ' if dry_run else ''}shrink {name} -> {new_name}  "
              f"{w}px -> {im.size[0]}px, {size0 // 1000} KB -> {len(data) // 1000} KB")
        after += len(data)
        if dry_run:
            continue

        ORIGINALS.mkdir(parents=True, exist_ok=True)
        shutil.move(src, free_path(ORIGINALS, name))
        (THUMBS / new_name).write_bytes(data)
        if new_name != name:
            renames[name] = new_name

    if renames and not dry_run:
        for old, new in renames.items():
            meta = re.sub(rf"^(image:\s*){re.escape(old)}\s*$", rf"\g<1>{new}", meta, flags=re.M)
        META.write_text(meta)

    print(f"\n{'would be ' if dry_run else ''}{before / 1e6:.1f} MB -> {after / 1e6:.1f} MB"
          + (f"; updated {len(renames)} image line(s) in meta.aml" if renames and not dry_run else ""))


if __name__ == "__main__":
    main(dry_run="--dry-run" in sys.argv)
