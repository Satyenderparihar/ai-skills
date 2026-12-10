---
name: motion-graphics-director
description: Direct and render professional-grade motion graphics video — kinetic typography, explainer animations, social/hook edits, logo stings and transitions — using a programmatic pipeline (Remotion / Python+PIL+ffmpeg). Use when the user asks to edit a video, build a motion graphics sequence, animate text/UI, cut a hook, or reproduce the pacing and visual language of a reference YouTube channel.
---

# Motion Graphics Director

Produce motion graphics video by **writing code that renders frames**, not by operating a GUI
NLE. This skill encodes the craft decisions (timing, easing, layout, sound) that separate
amateur edits from professional ones, then binds them to a render pipeline that reliably
outputs a finished MP4.

## 0. Reality check — read before promising anything

Be straight with the user about the boundary. Say it in one line, then move on to the work.

**This pipeline genuinely does:**
- Kinetic typography, lower thirds, title cards, logo bumps
- UI/device mockup animation, charts, counters, icon animation
- Cut-to-cut editing, beat-synced montage, hook construction, pacing
- Transitions (whip, mask wipe, scale-blur, glitch, match cut)
- Colour grading, film grain, vignette, chromatic aberration, bloom
- Fully deterministic output — same code, same video, every time

**This pipeline does not do:**
- Hand-keyframed organic character animation or expressive rigs
- True 3D (C4D / Element 3D / Blender-grade) — only faked 2D perspective
- GUI-only plugin looks (Trapcode Particular, Saber, deep glow stacks) at parity
- Art direction taste — it executes a specified look, it does not invent one
- Music licensing or soundtrack creation

If the request needs the "does not" column, say so plainly and propose the nearest achievable
version rather than quietly producing something weaker.

## 1. Reference teardown — do this first, every project

Never start animating before you have decomposed the target look into numbers. A "vibe" cannot
be rendered; a spec can.

For each reference clip, extract and record:

| Field | How to measure | Why it matters |
|---|---|---|
| `avg_shot_length` | `len(clip) / shot_count` | The single strongest signal of edit energy |
| `cuts_per_30s` | count scene changes | 8–14 = calm explainer, 25–45 = social hook |
| `cut_alignment` | cut times ÷ beat interval | If ~integer, the edit is beat-synced |
| `text_hold` | frames a text block stays put | Below 0.6s reads as noise, above 2.5s reads as slow |
| `ease_signature` | frame-diff curve of one move | Linear = robotic, `out_expo` = premium |
| `palette` | k-means on frames | Keep ≤3 hues + 1 accent |
| `contrast_ratio` | text vs bg luminance | Must clear 4.5:1, ideally 7:1 |
| `grain_amount` | high-freq energy | Clean vs filmic is a deliberate choice |

Helper to script this against a local file:

```bash
# shot boundaries via scene detection
ffmpeg -i ref.mp4 -filter:v "select='gt(scene,0.35)',showinfo" -f null - 2>&1 \
  | grep -oP 'pts_time:\K[0-9.]+' > cuts.txt

# palette
ffmpeg -i ref.mp4 -vf "fps=1/2,scale=200:-1" -q:v 3 frames/f%03d.jpg
```

If the user has not supplied a reference file and the network is unavailable, **state that the
teardown is based on category norms, not their specific reference** — do not imply you watched
something you could not open.

## 2. The timing system

Everything hangs off a tempo map. Build it once, then place every element against it.

```
BPM  →  beat = 60/BPM
     →  bar  = 4 beats
     →  sub-beat (for fast UI accents) = beat/2 or beat/3

Rules:
- A "hero" motion (title reveal, big transition) lands ON a bar downbeat.
- Supporting accents land on beats.
- Micro-motion (icon nudge, counter tick) may land on sub-beats.
- Never place a cut inside the last 120ms before a downbeat — it reads as a stutter.
```

### Easing — the most common tell of amateur work

Default/linear interpolation is why work looks cheap. Always specify:

| Intent | Curve | Notes |
|---|---|---|
| Element enters | `easeOutExpo` / cubic `(1-(1-t)^5)` | Fast in, long settle |
| Element exits | `easeInExpo` | Slow start, snap out |
| Move across screen | `easeInOutQuart` | Symmetric, weighty |
| Overshoot / pop | spring `stiffness 180, damping 14` | Slight overshoot only; >8% reads as toy |
| Ambient float | sine, period 4–6s, amplitude 4–8px | Never linear drift |
| Camera push | `easeOutCubic` over 1.5–3s | Slow continuous creep adds production value |

Durations: entries 0.35–0.55s, exits 0.25–0.35s, transitions 0.2–0.4s. Anything over 0.7s on a
single element is a stall unless it is the intentional hero moment.

## 3. Layout system

- Canvas: 1920×1080 (16:9), 1080×1920 (9:16), 1080×1080 (1:1). Design per-format — do not crop.
- Grid: 12 columns, 60px gutter, 96px outer margin at 1080p.
- Safe zones: 9:16 needs 220px top / 320px bottom clear for platform UI.
- Text: max 2 weights per project, max 2 sizes per screen. Body ≥ 40px at 1080p (mobile legibility).
- Anchor rules: titles left-aligned at the 96px margin or dead-centre — never a random offset.
- Motion contrast is mandatory: when type moves, the background holds. When the background
  moves, type holds. Both moving at once = mush.

## 4. Sound design

Half of perceived production value is audio. A silent motion graphic always looks cheaper.

- **Every single motion gets a sound.** Whoosh for travel, click for UI, riser into a reveal,
  sub-drop on a logo land, tick for counters.
- Levels: music −18 LUFS under VO; SFX peaks at −6 dBFS; master to −14 LUFS for YouTube.
- **Duck music** 4–6 dB under any VO using a sidechain, not manual keyframes.
- Leave 150ms of near-silence before a big reveal — the gap does more work than the hit.

## 5. Render pipeline

Two supported paths. Pick by what the job needs.

### Path A — Remotion (component-based, best for UI/typographic work)

```bash
npx create-video@latest --blank motion-project
cd motion-project && npm i
# scenes live in src/, one component per shot; compose with <Sequence from={...}>
npx remotion render src/index.ts Main out/video.mp4 --codec=h264 --crf=16
```

Use `interpolate` with explicit `easing` and `extrapolateLeft/Right: 'clamp'` — never default.

### Path B — Python frame render + ffmpeg (no Node, best for data/text/logo work)

```python
# render.py — deterministic frame generation
from PIL import Image, ImageDraw, ImageFont
import subprocess, math

W, H, FPS = 1920, 1080, 60
DUR = 5.0

def ease_out_expo(t):
    return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)

def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), (11, 11, 14))
    d = ImageDraw.Draw(img)
    p = ease_out_expo(min(t / 0.5, 1.0))          # 0.5s entry
    font = ImageFont.truetype("assets/Inter-Bold.ttf", 140)
    y = 540 + (1 - p) * 40                         # 40px rise, not a slide
    d.text((96, y), "SIGNAL", font=font, fill=(255, 255, 255), anchor="lm")
    return img

proc = subprocess.Popen([
    "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", "assets/music.wav",
    "-c:v", "libx264", "-preset", "slow", "-crf", "16",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "320k", "-shortest",
    "out/video.mp4"], stdin=subprocess.PIPE)

for i in range(int(DUR * FPS)):
    proc.stdin.write(frame(i).tobytes())
proc.stdin.close(); proc.wait()
```

Full working scaffold including the encoding wrapper ships in `scripts/`:

- `scripts/render.py` — frame loop + ffmpeg encoder, subframe-accurate
- `scripts/ease.py` — the easing library from §2
- `scripts/grade.py` — grain, vignette, chromatic aberration post-pass
- `scripts/beatmap.py` — BPM → beat grid JSON

### Export settings

| Target | Codec | CRF | Audio | Notes |
|---|---|---|---|---|
| YouTube master | H.264 | 16 | AAC 320k | `+faststart` |
| YouTube upload | H.264 | 18 | AAC 256k | Under 2GB |
| Shorts/Reels | H.264 | 18 | AAC 256k | 9:16, ≤60s |
| Alpha overlays | ProRes 4444 | — | — | `-pix_fmt yuva444p10le` |

## 6. Quality gate — run before delivering

Do not hand over a render that fails any of these:

1. **Contrast** — every text element ≥ 4.5:1 against what is actually behind it at that moment.
2. **Legibility test** — shrink to 480px wide. If text is unreadable, it is too small.
3. **Frame-density check** — sample 20 random frames. Any frame that looks like filler is a cut to remove.
4. **Easing audit** — no linear interpolation anywhere except deliberate constant-velocity loops.
5. **Audio pass** — nothing clips; SFX present on every motion; loudness ≈ −14 LUFS.
6. **First 3 seconds** — would this stop a scroll? If not, rebuild the hook, not the middle.
7. **Safe zones** — nothing critical under platform UI.

## 7. Working with the user's own footage

Ask for, and prefer, these inputs:

- Source clips (any format ffmpeg reads)
- Logo as **SVG or PNG with alpha** (not a JPEG on white)
- Brand fonts as `.ttf`/`.otf` files, or an explicit Google Fonts name
- Brand colours as hex
- Music track, or BPM + genre if they want a licensed recommendation
- The reference video whose look they want matched

Then: teardown (§1) → tempo map (§2) → storyboard as a table of `shot | in | out | content |
motion | sound` → render → quality gate (§6) → deliver MP4 + the source project so they can
change it.

## 8. Anti-patterns

Never ship these — each one is instantly recognisable as machine-made:

- Linear fades on everything
- Text that slides in from off-screen with no easing
- Arbitrary durations (1.3s, 2.7s) instead of musical values
- Shadows with a default 45° blur, or drop shadows on video
- More than 3 font sizes on one screen
- Every element animating simultaneously
- Centred text blocks with ragged line lengths
- Stock "whoosh" on every cut with no dynamics
- 4K export of 1080p-upscaled assets — upscaling is not resolution
