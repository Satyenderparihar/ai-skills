"""Deterministic frame renderer -> ffmpeg encoder.

Usage:
    python render.py                        # renders the built-in demo
    python render.py --out out/demo.mp4 --fps 60 --dur 5
    python render.py --audio assets/music.wav

Design notes:
 * Frames are generated in Python and piped as rawvideo into ffmpeg. No temp PNGs,
   no interframe surprises, sub-frame accurate.
 * The encoder is opened BEFORE the frame loop so the pipe stays warm; frames are
   written as we go rather than buffered in memory (a 5-minute 1080p60 clip is
   ~60 GB of raw frames — never materialise that).
 * Swap `frame()` for your scene. Keep the signature: frame(i) -> PIL.Image.
"""

import argparse
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ease import out_expo, sine_float, keyed, spring  # noqa: E402

W, H = 1920, 1080
BG = (11, 11, 14)
FG = (245, 245, 248)
ACCENT = (255, 84, 40)


def _font(size):
    """Best-effort font loader. Falls back to the PIL bitmap default if none found."""
    for path in (
        "assets/Inter-Bold.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def frame_factory(W, H, FPS):
    big = _font(int(W * 0.075))
    small = _font(int(W * 0.017))

    def frame(i):
        t = i / FPS
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)

        # --- ambient breathing accent bar (never linear) ---
        lift = sine_float(t, period=5.0, amplitude=6.0)
        d.rectangle([0, H - 8 + lift, W, H], fill=ACCENT)

        # --- hero title: 0.5s entry, easeOutExpo, 40px rise ---
        p = out_expo(min(t / 0.5, 1.0))
        y = H * 0.50 + (1 - p) * 40
        alpha_fill = FG if p > 0.02 else BG
        d.text((W * 0.05, y), "SIGNAL", font=big, fill=alpha_fill, anchor="lm")

        # --- secondary line: staggered 0.12s after the hero ---
        p2 = out_expo(max(0.0, min((t - 0.12) / 0.45, 1.0)))
        d.text((W * 0.05, y + W * 0.07 + (1 - p2) * 18), "MOTION SYSTEM",
               font=small, fill=ACCENT if p2 > 0.02 else BG, anchor="lm")

        # --- counter with spring pop, lands on beat ---
        n = int(keyed(t, [(0.9, 0), (1.9, 128), (99, 128)], ease=out_expo))
        s = spring(max(0.0, min((t - 0.9) / 0.5, 1.0)))
        d.text((W * 0.95, H * 0.14), f"{n:03d}", font=_font(int(W * 0.045)),
               fill=FG, anchor="rm")
        _ = s
        return img

    return frame


def encode(out_path, frame, fps, dur, audio=None, crf=16, preset="slow"):
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
    ]
    if audio:
        cmd += ["-i", audio]
    cmd += [
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "320k", "-shortest", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11"]
    else:
        cmd += ["-an"]
    cmd += [out_path]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(dur * fps)
    try:
        for i in range(total):
            proc.stdin.write(frame(i).tobytes())
            if i % (fps * 2) == 0:
                print(f"\r  {i}/{total} frames", end="", flush=True)
    finally:
        proc.stdin.close()
        proc.wait()
    print(f"\r  {total}/{total} frames -> {out_path}")
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed ({proc.returncode})")
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/demo.mp4")
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--dur", type=float, default=5.0)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--audio", default=None)
    a = ap.parse_args()
    encode(a.out, frame_factory(W, H, a.fps), a.fps, a.dur, audio=a.audio, crf=a.crf)


if __name__ == "__main__":
    main()
