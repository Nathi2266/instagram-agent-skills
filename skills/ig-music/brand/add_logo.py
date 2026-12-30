#!/usr/bin/env python3
"""Put the UMB logo in the footer of a finished video: bottom middle, every frame.

The house rule for Black Element videos (see ../SKILL.md, "The UMB logo"):
white logo with a soft shadow, centred, about 15% of the frame wide, its bottom
edge about 3% of the frame height above the bottom of the video. On a
1080x1920 reel that is a 158x118 logo with its bottom at y=1860.

Usage:
  python3 add_logo.py IN.mp4 OUT.mp4
  python3 add_logo.py IN.mp4 OUT.mp4 --logo umb_logo_white.png
  python3 add_logo.py --make-white umb_logo.png umb_logo_white.png   # rebuild the white version

Needs ffmpeg and ffprobe on PATH. --make-white also needs Pillow.
The audio is copied untouched, so a silent reel stays silent for the music picker.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WHITE = os.path.join(HERE, "umb_logo_white.png")

# Geometry at the 1080-wide design size. umb_logo_white.png is 239x198: a 158x118 logo
# inside 40 px of padding that holds the shadow.
DESIGN_W = 1080
PNG_PAD = 40
LOGO_H = 118
BOTTOM_MARGIN = 60


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"]


def add_logo(src, dst, logo=WHITE):
    w, h = probe(src)
    s = w / DESIGN_W
    y = h - (BOTTOM_MARGIN + LOGO_H + PNG_PAD) * s
    filt = (f"[1:v]scale=iw*{s:.4f}:-1[l];"
            f"[0:v][l]overlay=x=(W-w)/2:y={y:.1f}:format=auto,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", logo, "-filter_complex", filt,
                    "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-profile:v", "high", "-c:a", "copy", "-movflags", "+faststart", dst], check=True)
    print(f"logo added: {dst} ({w}x{h})")


def make_white(src, dst):
    """Black transparent logo -> white logo with a soft drop shadow, 239x198."""
    from PIL import Image, ImageFilter
    im = Image.open(src).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    k = 4                                                 # work at 4x, then scale down
    lw = round(im.width * LOGO_H / im.height)
    a = im.resize((lw * k, LOGO_H * k), Image.LANCZOS).getchannel("A")
    pad = PNG_PAD * k
    alpha = Image.new("L", (a.width + 2 * pad, a.height + 2 * pad), 0)
    alpha.paste(a, (pad, pad))
    shadow_a = alpha.filter(ImageFilter.GaussianBlur(10 * k)).point(lambda v: int(v * 0.55))
    shadow = Image.new("RGBA", alpha.size, (0, 0, 0, 0)); shadow.putalpha(shadow_a)
    white = Image.new("RGBA", alpha.size, (255, 255, 255, 0)); white.putalpha(alpha)
    out = Image.new("RGBA", alpha.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (0, 3 * k)); out.alpha_composite(white)
    out.resize((out.width // k, out.height // k), Image.LANCZOS).save(dst)
    print(f"white logo written: {dst}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--logo", default=WHITE, help="logo PNG (default: umb_logo_white.png next to this script)")
    ap.add_argument("--make-white", action="store_true", help="build the white logo from the original PNG")
    a = ap.parse_args()
    if a.make_white:
        make_white(a.src, a.dst)
    else:
        if not os.path.exists(a.logo):
            sys.exit(f"logo not found: {a.logo}")
        add_logo(a.src, a.dst, a.logo)


if __name__ == "__main__":
    main()
