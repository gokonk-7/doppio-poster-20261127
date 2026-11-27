#!/usr/bin/env python3
"""Entrypoint for the Doppio poster bounty.

Copies POST.json (the X post's address) and the poster entry.png into
the grader's output directory, and nothing else. Writes ONLY to
MAKEFUN_OUTPUT_DIR (or /output); never into the repository directory.

The grader runs in a plain python3.13 image without Pillow and with a
read-only repo dir, so:
  - if Pillow is available, entry.png is opened through it first (verifying
    it is a valid image), then copied byte-for-byte;
  - if Pillow is missing, entry.png is copied byte-for-byte instead.
Either way the output bytes are identical on every run.
"""
import json
import os
import shutil
import sys

BOT_DIR = os.environ.get(
    "MAKEFUN_BOT_DIR", os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    post_src = os.path.join(BOT_DIR, "POST.json")
    with open(post_src, "r", encoding="utf-8") as fh:
        post = json.load(fh)
    url = post.get("url", "")
    if (not isinstance(url, str) or not url.startswith("https://x.com/")
            and not url.startswith("https://twitter.com/")):
        print("POST.json does not hold a post URL yet", file=sys.stderr)
        return 1
    if "<" in url or ">" in url:
        print("POST.json still holds the placeholder URL", file=sys.stderr)
        return 1
    shutil.copyfile(post_src, os.path.join(OUTPUT_DIR, "POST.json"))

    png_src = os.path.join(BOT_DIR, "entry.png")
    png_dst = os.path.join(OUTPUT_DIR, "entry.png")
    try:
        from PIL import Image
    except ImportError:
        Image = None
    if Image is not None:
        with Image.open(png_src) as im:
            im.load()  # verify the poster is a valid image
    shutil.copyfile(png_src, png_dst)
    print(f"handed in {url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
