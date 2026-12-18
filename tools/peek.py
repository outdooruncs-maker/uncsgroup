#!/usr/bin/env python3
"""Look at pictures cheaply: tile one or more images (or video frames) into a single small JPEG.

Opening each picture full size costs about 1,500 tokens apiece, and every picture stays in the
session for the rest of the run. Check them on one contact sheet instead, then open a single
picture at full size only when the sheet leaves a real doubt.

  python3 tools/peek.py IMG_OR_MP4 [...] [--out /tmp/peek.jpg] [--width 320] [--cols 4]
          [--at 2.0] [--box X0,X1,BOTTOM]

Prints the sheet's path; open that one file. Each tile is labeled with its file name and pixel
size, so blurry or tiny originals show up. For a video, the frame at --at seconds is used.
--box draws a safe area on 1080-wide video frames (e.g. 175,905,260 for the Reels text rule).
"""
import argparse
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageOps


def frame(path, at):
    tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False).name
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(at), "-i", path, "-frames:v", "1", tmp], check=True)
    return tmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="/tmp/peek.jpg")
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--at", type=float, default=2.0)
    ap.add_argument("--box", default="")
    a = ap.parse_args()

    tiles = []
    for f in a.files:
        try:
            is_video = f.lower().endswith((".mp4", ".mov", ".webm"))
            src = frame(f, a.at) if is_video else f
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            w0, h0 = im.size
            if is_video and a.box:
                x0, x1, bottom = (int(v) for v in a.box.split(","))
                s = w0 / 1080
                ImageDraw.Draw(im).rectangle([x0 * s, 0, x1 * s, h0 - bottom * s], outline=(255, 0, 255), width=max(2, int(4 * s)))
            im.thumbnail((a.width, a.width * 2))
            label = f"{os.path.basename(f)[:44]}  {w0}x{h0}"
        except Exception as e:  # keep going; show the failure on the sheet
            im = Image.new("RGB", (a.width, a.width // 2), (60, 0, 0))
            label = f"{os.path.basename(f)[:30]} ERROR {e}"[:60]
        tile = Image.new("RGB", (a.width, im.height + 18), "white")
        tile.paste(im, ((a.width - im.width) // 2, 18))
        ImageDraw.Draw(tile).text((3, 3), label, fill=(0, 0, 0))
        tiles.append(tile)

    cols = max(1, min(a.cols, len(tiles)))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    H = sum(max(t.height for t in r) + 6 for r in rows)
    sheet = Image.new("RGB", (cols * (a.width + 6), H), (230, 230, 230))
    y = 0
    for r in rows:
        for c, t in enumerate(r):
            sheet.paste(t, (c * (a.width + 6), y))
        y += max(t.height for t in r) + 6
    sheet.save(a.out, quality=80)
    print(a.out)


if __name__ == "__main__":
    main()
