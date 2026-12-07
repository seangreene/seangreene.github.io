"""
Download the social-share image (og:image) for every story in _data/meta.aml
that has a blank `image:` line, and save it to assets/images/thumbs/.

Run from the repo root on your own computer:
    python3 _workspace/fetch_thumbs.py

It prints each saved filename. Put that name on the story's `image:` line
(or ask Claude to do it). Review each image before publishing: many share
images are staff photos, and you may prefer a crop of your own graphic.
"""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AML = ROOT / "_data" / "meta.aml"
OUT = ROOT / "assets" / "images" / "thumbs"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh) thumbnail-fetch for personal portfolio"}


def stories(text):
    """Yield (url, image) for each story in the [clips] array."""
    block = text.split("[clips]", 1)[1].split("\n[]", 1)[0]
    for chunk in re.split(r"\n(?=headline:)", block):
        url = re.search(r"^url:\s*(\S+)", chunk, re.M)
        img = re.search(r"^image:[ \t]*(.*)$", chunk, re.M)
        if url:
            yield url.group(1), (img.group(1).strip() if img else "")


def og_image(page_url):
    req = urllib.request.Request(page_url, headers=UA)
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', html) or \
        re.search(r'<meta[^>]+content="([^"]+)"[^>]+property="og:image"', html)
    return m.group(1).replace("&amp;", "&") if m else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for url, image in stories(AML.read_text()):
        if image:
            continue
        slug = url.rstrip("/").split("/")[-1][:60]
        try:
            src = og_image(url)
            if not src:
                print(f"no og:image found: {url}")
                continue
            ext = ".png" if ".png" in src.lower() else ".jpg"
            dest = OUT / f"{slug}{ext}"
            req = urllib.request.Request(src, headers=UA)
            dest.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            print(f"{dest.name}  <-  {url}")
        except Exception as e:
            print(f"failed ({e}): {url}")


if __name__ == "__main__":
    main()
