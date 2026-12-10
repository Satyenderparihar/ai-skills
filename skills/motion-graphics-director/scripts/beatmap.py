"""Build a beat grid from a BPM (or detect tempo with librosa if present).

Writes a JSON tempo map that the renderer and the cut list both read, so the
edit and the animation are guaranteed to agree about where the beats are.

Usage:
    python beatmap.py --bpm 128 --bars 32 --out out/beatmap.json
    python beatmap.py --detect assets/music.wav --out out/beatmap.json

Then in a scene:
    bm = json.load(open("out/beatmap.json"))
    t_cut = bm["bars"][4]          # land a cut on bar 5's downbeat
"""

import argparse
import json
import os


def from_bpm(bpm, bars, beats_per_bar=4):
    beat = 60.0 / bpm
    bar = beat * beats_per_bar
    return {
        "source": "bpm",
        "bpm": bpm,
        "beats_per_bar": beats_per_bar,
        "beat": round(beat, 6),
        "bar": round(bar, 6),
        "beats": [round(i * beat, 6) for i in range(bars * beats_per_bar)],
        "bars": [round(i * bar, 6) for i in range(bars + 1)],
        "sub_beats": {
            "half": round(beat / 2, 6),
            "third": round(beat / 3, 6),
            "quarter": round(beat / 4, 6),
        },
    }


def from_audio(path, bpm_hint=None):
    try:
        import librosa
    except ImportError:
        raise SystemExit(
            "librosa not installed. Either `pip install librosa`, or pass --bpm "
            "explicitly (recommended — detection is unreliable on heavily "
            "compressed or sparse tracks)."
        )
    y, sr = librosa.load(path, mono=True)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="time",
                                                 start_bpm=bpm_hint or 120)
    beats = [round(float(b), 4) for b in beat_frames]
    bpm = float(tempo if not hasattr(tempo, "__len__") else tempo[0])
    return {
        "source": "detected",
        "bpm": round(bpm, 3),
        "beats": beats,
        "bars": beats[::4],
        "beat": round(60.0 / bpm, 6),
        "bar": round(4 * 60.0 / bpm, 6),
        "beats_per_bar": 4,
        "warning": "Detected tempo drifts on live/sparse tracks — verify before trusting every cut.",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--detect")
    ap.add_argument("--bars", type=int, default=32)
    ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--out", default="out/beatmap.json")
    a = ap.parse_args()

    if a.detect:
        data = from_audio(a.detect, bpm_hint=a.bpm)
    elif a.bpm:
        data = from_bpm(a.bpm, a.bars, a.beats_per_bar)
    else:
        raise SystemExit("pass --bpm or --detect")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(data, f, indent=2)
    print(f"bpm={data['bpm']} beat={data['beat']}s bar={data['bar']}s -> {a.out}")


if __name__ == "__main__":
    main()
