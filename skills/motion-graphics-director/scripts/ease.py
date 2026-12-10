"""Easing library. Every motion in this pipeline uses one of these — never linear.

All functions take t in [0,1] and return an eased value in [0,1] (or slightly beyond,
for the spring/overshoot variants), which the caller maps onto the property range.
"""

import math


def _clamp(t):
    return 0.0 if t < 0 else (1.0 if t > 1 else t)


# ---- polynomial family -------------------------------------------------------

def linear(t):
    return _clamp(t)


def quad_in(t):
    t = _clamp(t); return t * t


def quad_out(t):
    t = _clamp(t); return 1 - (1 - t) ** 2


def cubic_in(t):
    t = _clamp(t); return t ** 3


def cubic_out(t):
    t = _clamp(t); return 1 - (1 - t) ** 3


def quart_in_out(t):
    t = _clamp(t)
    return 8 * t ** 4 if t < 0.5 else 1 - (-2 * t + 2) ** 4 / 2


# ---- exponential family (the "premium" look) ---------------------------------

def out_expo(t):
    t = _clamp(t)
    return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)


def in_expo(t):
    t = _clamp(t)
    return 0.0 if t <= 0 else 2 ** (10 * t - 10)


def in_out_expo(t):
    t = _clamp(t)
    if t <= 0: return 0.0
    if t >= 1: return 1.0
    return 2 ** (20 * t - 10) / 2 if t < 0.5 else (2 - 2 ** (-20 * t + 10)) / 2


# ---- back / overshoot --------------------------------------------------------

def out_back(t, s=1.20):
    """Overshoots by ~(s-1) then settles. s=1.2 -> ~9% overshoot."""
    t = _clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def out_elastic(t, amp=0.30, period=0.35):
    t = _clamp(t)
    if t in (0.0, 1.0):
        return t
    return 1 + amp * 2 ** (-10 * t) * math.sin((t - period / 4) * (2 * math.pi) / period)


# ---- spring (physical, for UI pops) -----------------------------------------

def spring(t, stiffness=180.0, damping=14.0, mass=1.0, fps=60.0, steps=None):
    """Integrated damped spring, normalised to settle at 1.0.

    Slightly more expensive than the closed forms but gives believable weight.
    Amplitude is clamped so it never reads as a toy bounce.
    """
    n = steps or max(1, int(_clamp(t) * fps))
    x, v = 0.0, 0.0
    dt = 1.0 / fps
    for _ in range(n):
        a = (-stiffness * (x - 1.0) - damping * v) / mass
        v += a * dt
        x += v * dt
    return max(-0.12, min(1.12, x))


# ---- ambient -----------------------------------------------------------------

def sine_float(t, period=4.0, amplitude=1.0):
    """For idle/breathing motion. Returned value is an OFFSET, not a 0-1 progress."""
    return amplitude * math.sin(2 * math.pi * t / period)


# ---- timeline helper ---------------------------------------------------------

def keyed(t, keys, ease=out_expo):
    """Interpolate between (time, value) keys with a given easing per segment.

    keys = [(0.0, 0), (0.5, 100), (1.2, 100), (1.6, 0)]
    Clamps outside the first/last key.
    """
    if not keys:
        return 0.0
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            if t1 == t0:
                return v1
            return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0))
    return keys[-1][1]


EASINGS = {
    "linear": linear,
    "quad_in": quad_in, "quad_out": quad_out,
    "cubic_in": cubic_in, "cubic_out": cubic_out,
    "quart_in_out": quart_in_out,
    "out_expo": out_expo, "in_expo": in_expo, "in_out_expo": in_out_expo,
    "out_back": out_back, "out_elastic": out_elastic,
}
