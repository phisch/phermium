#!/usr/bin/env python3
"""Renders the icon and the flat logo into this folder. Needs numpy and Pillow."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent

# size: ring outer radius, ring inner radius, nucleus radius, gap, glow
# All lengths are whole pixels of that size, so edges land on the pixel grid.
SIZES = {
    16: (7, 4, 2, 2, 0),
    22: (9, 5, 2, 2, 0),
    24: (10, 5, 2, 2, 0),
    32: (13, 7, 3, 3, 0),
    48: (18, 10, 4, 3, 0.12),
    64: (24, 13, 6, 4, 0.2),
    128: (46, 25, 11, 7, 0.22),
    256: (91, 50, 22, 14, 0.22),
    512: (182, 100, 44, 28, 0.22),
    1024: (364, 200, 88, 56, 0.22),
}

BACKGROUND = (0x2C, 0x30, 0x38), (0x08, 0x09, 0x0C)
BLADE = (255, 255, 255)
NUCLEUS = (0x6C, 0xC0, 0xFF), (0x14, 0x70, 0xFF)

# The flat logo has one color and no background. It fills a 56 unit canvas.
FLAT = 56
FLAT_RADIUS, FLAT_WIDTH, FLAT_CORE, FLAT_GAP = 20.5, 12, 6.5, 4.5
FLAT_SWEEP = 120 - math.degrees(2 * math.asin((FLAT_WIDTH + FLAT_GAP) / 2 / FLAT_RADIUS))
GRAY = (0x5F, 0x63, 0x68)

LICENSE = """// You can use, redistribute, and/or modify this source code under
// the terms of the GPL-3.0 license that can be found in the LICENSE file.
"""


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def opacity(turn, middle, half, gap):
    """Of a blade, turn being its angle from 0 to 1. It's gone before the next blade starts."""
    start = math.degrees(math.asin(half / middle)) / 120
    end = 1 - math.degrees(2 * math.asin((half + gap) / 2 / middle)) / 120
    t = np.clip((turn - start) / (end - start), 0, 1)
    return 1 - t * t * (3 - 2 * t)


def png(size):
    outer, inner, core, gap, glow = SIZES[size]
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
    blade = np.where(near <= half, 1, ring * opacity((angle % 120) / 120, middle, half, gap))
    color = mix(color, BLADE, blade)

    color = np.where((r <= core)[..., None], mix(*NUCLEUS, np.clip(y / core / 2 + 0.5, 0, 1)), color)

    alpha = (r <= size / 2).astype(float)[..., None]
    grid = lambda a: a.reshape(size, ss, size, ss, -1).mean(axis=(1, 3))
    a = grid(alpha)
    rgb = grid(color * alpha) / np.maximum(a, 1e-9)
    return Image.fromarray(np.dstack([rgb, a * 255]).round().astype(np.uint8), "RGBA")


def svg():
    size, steps = 256, 90
    outer, inner, core, gap, glow = SIZES[size]
    middle, half = (outer + inner) / 2, (outer - inner) / 2
    rgb = lambda c: "#%02x%02x%02x" % tuple(int(round(v)) for v in c)
    point = lambda deg: "%.2f %.2f" % (128 * math.sin(math.radians(deg)), -128 * math.cos(math.radians(deg)))

    def gradient(name, colors):
        return (f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{rgb(colors[0])}"/>'
                f'<stop offset="1" stop-color="{rgb(colors[1])}"/></linearGradient>')

    # SVG has no conic gradients, so the mask is made of wedges that overlap
    wedges = "".join(
        f'<path d="M0 0L{point(i)}A128 128 0 0 1 {point(i + 2)}z" fill="{rgb([255 * value] * 3)}"/>'
        for i in range(steps) if (value := opacity((i + 0.5) / 120, middle, half, gap)) > 0)
    fade = "".join(f'<g transform="rotate({a})">{wedges}</g>' for a in (0, 120, 240))
    caps = "".join(f'<circle cy="{-middle}" r="{half}" transform="rotate({a})"/>' for a in (0, 120, 240))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="-128 -128 256 256">
<defs>{gradient("b", BACKGROUND)}{gradient("n", NUCLEUS)}
<radialGradient id="g"><stop offset=".5" stop-color="{rgb(NUCLEUS[1])}" stop-opacity="{glow}"/><stop offset="1" stop-color="{rgb(NUCLEUS[1])}" stop-opacity="0"/></radialGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="-128" y="-128" width="256" height="256">{fade}</mask></defs>
<circle r="128" fill="url(#b)"/><circle r="{core * 2}" fill="url(#g)"/>
<circle r="{middle}" fill="none" stroke="{rgb(BLADE)}" stroke-width="{half * 2}" mask="url(#m)"/>
<g fill="{rgb(BLADE)}">{caps}</g>
<circle r="{core}" fill="url(#n)"/>
</svg>
'''


def flat_arcs():
    """Start and end of the three blades, from the center."""
    point = lambda deg: (FLAT_RADIUS * math.sin(math.radians(deg)), -FLAT_RADIUS * math.cos(math.radians(deg)))
    return [(point(a), point(a + FLAT_SWEEP)) for a in (0, 120, 240)]


def flat_png(size, color):
    ss = 16
    axis = ((np.arange(size * ss) + 0.5) / ss / size - 0.5) * FLAT
    x, y = np.meshgrid(axis, axis)
    r = np.hypot(x, y)
    angle = (np.degrees(np.arctan2(y, x)) + 90) % 120
    shape = (r <= FLAT_CORE) | ((abs(r - FLAT_RADIUS) <= FLAT_WIDTH / 2) & (angle <= FLAT_SWEEP))
    for arc in flat_arcs():
        for px, py in arc:
            shape |= np.hypot(x - px, y - py) <= FLAT_WIDTH / 2
    alpha = shape.reshape(size, ss, size, ss).mean(axis=(1, 3)) * 255
    image = Image.new("RGBA", (size, size), color)
    image.putalpha(Image.fromarray(alpha.round().astype(np.uint8)))
    return image


def flat_svg():
    arcs = "".join(f"M{a:.2f} {b:.2f}A{FLAT_RADIUS} {FLAT_RADIUS} 0 0 1 {c:.2f} {d:.2f}" for (a, b), (c, d) in flat_arcs())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-28 -28 56 56">
<path d="{arcs}" fill="none" stroke="currentColor" stroke-width="{FLAT_WIDTH}" stroke-linecap="round"/>
<circle r="{FLAT_CORE}" fill="currentColor"/>
</svg>
'''


def vector_icon(canvas, scale, background=None, blade=None, nucleus=None):
    """Chromium's .icon format."""
    argb = lambda c: ["PATH_COLOR_ARGB, 0xFF, " + ", ".join(f"0x{v:02X}" for v in c)] if c else []
    number = lambda v: f"{v:.2f}f"
    at = lambda p: f"{number(p[0] * scale + canvas / 2)}, {number(p[1] * scale + canvas / 2)}"
    out = [f"CANVAS_DIMENSIONS, {canvas}"]
    if background:
        out += ["NEW_PATH", *argb(background), f"CIRCLE, {canvas // 2}, {canvas // 2}, {canvas // 2}"]
    for start, end in flat_arcs():
        radius = number(FLAT_RADIUS * scale)
        out += ["NEW_PATH", *argb(blade), f"STROKE, {number(FLAT_WIDTH * scale)}", f"MOVE_TO, {at(start)}",
                f"ARC_TO, {radius}, {radius}, 0, 0, 1, {at(end)}"]
    out += ["NEW_PATH", *argb(nucleus), f"CIRCLE, {canvas // 2}, {canvas // 2}, {number(FLAT_CORE * scale)}"]
    return LICENSE + "\n" + ",\n".join(out) + "\n"


def wordmark(height, color, font):
    font = ImageFont.truetype(font, round(height * 0.78))
    font.set_variation_by_axes([500])
    text = round(height * 1.2)
    image = Image.new("RGBA", (text + math.ceil(font.getlength("Phermium")) + 2, height), (*color, 0))
    logo = round(height * 0.88)
    image.paste(flat_png(logo, color), (0, (height - logo) // 2))
    ImageDraw.Draw(image).text((text, height / 2), "Phermium", fill=color, font=font, anchor="lm")
    return image


if __name__ == "__main__":
    for size in SIZES:
        png(size).save(OUT / f"{size}.png", optimize=True)
    (OUT / "phermium.svg").write_text(svg())

    (OUT / "flat.svg").write_text(flat_svg())
    (OUT / "flat.icon").write_text(vector_icon(FLAT, 1))
    (OUT / "color.icon").write_text(
        vector_icon(256, 256 / FLAT * 0.72, (0x14, 0x16, 0x1B), BLADE, NUCLEUS[1]))
    for size in (16, 22, 32):
        flat_png(size, GRAY).save(OUT / f"flat-{size}.png", optimize=True)
    # Only when given a variable font with a weight axis.
    if len(sys.argv) > 1:
        for name, color in ("black", (0, 0, 0)), ("white", (255, 255, 255)):
            for height in 32, 64:
                wordmark(height, color, sys.argv[1]).save(OUT / f"wordmark-{name}-{height}.png", optimize=True)
