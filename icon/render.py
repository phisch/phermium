#!/usr/bin/env python3
"""Renders the icon as PNGs and an SVG into this folder. Needs numpy and Pillow."""

import math
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent

# size: ring outer radius, ring inner radius, nucleus radius, gap, fade, glow
# All lengths are whole pixels of that size, so edges land on the pixel grid.
SIZES = {
    16: (7, 4, 2, 2, 0.88, 0),
    22: (9, 5, 2, 2, 0.80, 0),
    24: (10, 5, 2, 2, 0.80, 0),
    32: (13, 7, 3, 3, 0.76, 0),
    48: (18, 10, 4, 3, 0.66, 0.12),
    64: (24, 13, 6, 4, 0.62, 0.2),
    128: (46, 25, 11, 7, 0.58, 0.22),
    256: (91, 50, 22, 14, 0.58, 0.22),
    512: (182, 100, 44, 28, 0.58, 0.22),
    1024: (364, 200, 88, 56, 0.58, 0.22),
}

BACKGROUND = (0x2C, 0x30, 0x38), (0x08, 0x09, 0x0C)
BLADE = (255, 255, 255), (0x1A, 0x20, 0x30)
NUCLEUS = (0x6C, 0xC0, 0xFF), (0x14, 0x70, 0xFF)


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def fade_at(turn, fade):
    """How far a blade has faded, turn being its angle from 0 to 1."""
    return fade * np.clip((turn - 0.05) / 0.83, 0, 1) ** 0.9


def png(size):
    outer, inner, core, gap, fade, glow = SIZES[size]
    middle, half = (outer + inner) / 2, (outer - inner) / 2
    ss = 16 if size <= 128 else 4
    axis = (np.arange(size * ss) + 0.5) / ss - size / 2
    x, y = np.meshgrid(axis, axis)
    r = np.hypot(x, y)

    color = mix(*BACKGROUND, y / size + 0.5)
    halo = glow * np.clip(1 - (r / core - 1) / 1.0, 0, 1) * (r > core)
    color = mix(color, NUCLEUS[1], halo)

    ring = (r <= outer) & (r >= inner)
    angle = (np.degrees(np.arctan2(y, x)) + 90) % 360
    caps = [(middle * math.sin(a), -middle * math.cos(a)) for a in np.radians((0, 120, 240))]
    near = np.min([np.hypot(x - cx, y - cy) for cx, cy in caps], axis=0)
    # a blade starts at its cap, and stops where the gap around the next cap begins
    turn = (angle % 120) / 120
    blade = ring & ((near > half + gap) | (turn < 0.5))
    color = np.where(blade[..., None], mix(*BLADE, fade_at(turn, fade)), color)
    color = np.where((near <= half)[..., None] & ~(blade & (turn < 0.5))[..., None], BLADE[0], color)

    color = np.where((r <= core)[..., None], mix(*NUCLEUS, np.clip(y / core / 2 + 0.5, 0, 1)), color)

    alpha = (r <= size / 2).astype(float)[..., None]
    grid = lambda a: a.reshape(size, ss, size, ss, -1).mean(axis=(1, 3))
    a = grid(alpha)
    rgb = grid(color * alpha) / np.maximum(a, 1e-9)
    return Image.fromarray(np.dstack([rgb, a * 255]).round().astype(np.uint8), "RGBA")


def svg():
    size = 256
    outer, inner, core, gap, fade, glow = SIZES[size]
    middle, width, steps = (outer + inner) / 2, outer - inner, 120
    rgb = lambda c: "#%02x%02x%02x" % tuple(int(round(v)) for v in c)
    point = lambda deg: "%.2f %.2f" % (middle * math.sin(math.radians(deg)), -middle * math.cos(math.radians(deg)))

    def arcs(last):
        return "".join(
            f'<path d="M{point(i)}A{middle} {middle} 0 0 1 {point(min(i + 2, 120))}" stroke="{rgb(mix(*BLADE, fade_at(i / steps, fade)))}"/>'
            for i in range(last))

    def thrice(s):
        return "".join(f'<g transform="rotate({a})">{s}</g>' for a in (0, 120, 240))

    def gradient(name, colors):
        return (f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{rgb(colors[0])}"/>'
                f'<stop offset="1" stop-color="{rgb(colors[1])}"/></linearGradient>')

    cap = lambda radius, fill: f'<circle cy="{-middle}" r="{radius}" fill="{fill}" stroke="none"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="-128 -128 256 256">
<defs>{gradient("b", BACKGROUND)}{gradient("n", NUCLEUS)}
<radialGradient id="g"><stop offset=".5" stop-color="{rgb(NUCLEUS[1])}" stop-opacity="{glow}"/><stop offset="1" stop-color="{rgb(NUCLEUS[1])}" stop-opacity="0"/></radialGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="-128" y="-128" width="256" height="256"><path fill="#fff" d="M-128-128h256v256h-256z"/>{thrice(cap(width / 2 + gap, "#000"))}</mask></defs>
<circle r="128" fill="url(#b)"/><circle r="{core * 2}" fill="url(#g)"/>
<g fill="none" stroke-width="{width}"><g mask="url(#m)">{thrice(arcs(steps))}</g>{thrice(cap(width / 2, rgb(BLADE[0])) + arcs(60))}</g>
<circle r="{core}" fill="url(#n)"/>
</svg>
'''


if __name__ == "__main__":
    for size in SIZES:
        png(size).save(OUT / f"{size}.png", optimize=True)
    (OUT / "phermium.svg").write_text(svg())
