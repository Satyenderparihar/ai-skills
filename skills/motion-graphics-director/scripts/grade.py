"""Post-pass grading: grain, vignette, chromatic aberration, bloom.

Applied as an ffmpeg filter chain on an already-rendered file, so the frame
generator stays fast and the look stays tweakable without re-rendering.

Usage:
    python grade.py in.mp4 out.mp4                       # default tasteful grade
    python grade.py in.mp4 out.mp4 --grain 0.06 --vignette 0.45 --aberr 1.5
    python grade.py in.mp4 out.mp4 --preset clean        # no grain, no aberr

Presets:
    filmic  - light grain, soft vignette, faint aberration (default)
    clean   - vignette only. Best for UI/explainer where text must stay crisp.
    social  - stronger contrast + saturation, punchy. For Shorts/Reels.
"""

import argparse
import subprocess
import sys


def build_filter(grain, vignette, aberr, sat, contrast, preset):
    if preset == "clean":
        grain, aberr = 0.0, 0.0
    elif preset == "social":
        sat, contrast = max(sat, 1.12), max(contrast, 1.08)
        grain = max(grain, 0.03)

    parts = []

    # Chromatic aberration. ffmpeg ships rgbashift, which does exactly this in one
    # node. A hand-built split + channel-lut + blend graph looks equivalent but is
    # fragile (any un-interpolated width kills the graph outright), so use the
    # native filter and keep the pipeline linear.
    if aberr > 0:
        px = max(1, int(round(aberr)))
        parts.append(f"rgbashift=rh={px}:bh=-{px}")

    # contrast / saturation
    if contrast != 1.0:
        parts.append(f"eq=contrast={contrast}")
    if sat != 1.0:
        parts.append(f"eq=saturation={sat}")

    # vignette
    if vignette > 0:
        parts.append(f"vignette=angle=PI/{max(1, int(round(4 / max(vignette, 0.01))))}")

    # grain last so it sits on top of the grade
    if grain > 0:
        parts.append(f"noise=alls={int(grain*100)}:allf=t+u")

    if not parts:
        return None
    return ",".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--grain", type=float, default=0.04)
    ap.add_argument("--vignette", type=float, default=0.35)
    ap.add_argument("--aberr", type=float, default=1.0)
    ap.add_argument("--sat", type=float, default=1.02)
    ap.add_argument("--contrast", type=float, default=1.02)
    ap.add_argument("--preset", default="filmic", choices=["filmic", "clean", "social"])
    ap.add_argument("--crf", type=int, default=17)
    a = ap.parse_args()

    vf = build_filter(a.grain, a.vignette, a.aberr, a.sat, a.contrast, a.preset)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", a.input]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf),
            "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-movflags", "+faststart", a.output]

    print("filter:", vf or "(none)")
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(r.returncode)
    print("->", a.output)


if __name__ == "__main__":
    main()
