"""Netrosa sitemap icons: shared drawing grammar plus one function per icon.

Style contract (taken from the supplied cart / click / calendar / gear references):
  * Body in the text colour (currentColor): thin square-cornered outlines for the faces
    that face the viewer, solid fills for the faces turned away (oblique 3D, depth
    falling down-right).
  * One accent: hand-drawn, brush-tapered marks in Netrosa pink, class "ia" so the
    site's `.icon .ia` rule can swap it for pink-on-dark.
  * Faces are left transparent (no white fills), so the icon works on any background.

Full icons sit on a 160 grid; mini icons are separate, simplified drawings on a 24 grid.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

PINK = "#db2777"


# --------------------------------------------------------------------------- helpers
def f(v: float, nd: int = 2) -> str:
    s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _smooth_closed(pts: list[tuple[float, float]], nd: int) -> str:
    """Closed Catmull-Rom spline through pts, as cubic Beziers."""
    n = len(pts)
    out = [f"M{f(pts[0][0], nd)} {f(pts[0][1], nd)}"]
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(
            "C" + " ".join(f(v, nd) for v in (*c1, *c2, *p2))
        )
    return "".join(out) + "Z"


def brush(
    p0: tuple[float, float],
    p1: tuple[float, float],
    width: float,
    rnd: random.Random,
    bend: float = 0.0,
    taper: float = 0.2,
    wobble: float = 0.09,
    samples: int = 10,
    nd: int = 2,
) -> str:
    """One hand-drawn marker stroke: near-even width, round ends, a slight bow,
    a little thinner where the pen lifts off, and a softly uneven edge."""
    (x0, y0), (x1, y1) = p0, p1
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / length, (x1 - x0) / length
    cx = (x0 + x1) / 2 + nx * bend * length
    cy = (y0 + y1) / 2 + ny * bend * length
    ph1, ph2 = rnd.uniform(0, 6.283), rnd.uniform(0, 6.283)

    def at(t: float):
        mt = 1 - t
        x = mt * mt * x0 + 2 * mt * t * cx + t * t * x1
        y = mt * mt * y0 + 2 * mt * t * cy + t * t * y1
        tx = 2 * mt * (cx - x0) + 2 * t * (x1 - cx)
        ty = 2 * mt * (cy - y0) + 2 * t * (y1 - cy)
        tl = math.hypot(tx, ty)
        noise = 0.6 * math.sin(6.283 * 1.3 * t + ph1) + 0.4 * math.sin(6.283 * 2.9 * t + ph2)
        hw = width / 2 * (1 - taper * t) * (1 + wobble * noise)
        return x, y, tx / tl, ty / tl, hw

    left, right = [], []
    for i in range(samples + 1):
        x, y, tx, ty, hw = at(i / samples)
        left.append((x - ty * hw, y + tx * hw))
        right.append((x + ty * hw, y - tx * hw))

    def cap(t: float, sign: int):
        # half circle around the stroke end, from the left side to the right side
        x, y, tx, ty, hw = at(t)
        pts = []
        for k in (1, 2, 3):
            a = math.pi * k / 4
            ca, sa = math.cos(a), math.sin(a)
            # rotate the left normal toward the travel direction (sign=+1 at the end)
            lx, ly = -ty, tx
            pts.append((x + hw * (lx * ca + sign * tx * sa), y + hw * (ly * ca + sign * ty * sa)))
        return pts

    end_cap = cap(1.0, +1)
    start_cap = cap(0.0, -1)
    pts = left + end_cap + right[::-1] + start_cap[::-1]
    # the end cap goes left -> right, so the start cap must go right -> left
    return _smooth_closed(pts, nd)


def burst(
    origin: tuple[float, float],
    angles: list[float],
    r0: float,
    lengths: list[float],
    width: float,
    seed: int,
    wobble: float = 0.09,
    nd: int = 2,
) -> list[str]:
    """Radiating 'pop' marks, uneven like the references: each one a marker stroke."""
    rnd = random.Random(seed)
    ox, oy = origin
    marks = []
    for a, ln in zip(angles, lengths):
        a = math.radians(a + rnd.uniform(-5, 5))
        r_start = r0 * rnd.uniform(0.9, 1.1)
        dx, dy = math.cos(a), math.sin(a)
        p0 = (ox + dx * r_start, oy + dy * r_start)
        p1 = (ox + dx * (r_start + ln), oy + dy * (r_start + ln))
        marks.append(
            brush(p0, p1, width * rnd.uniform(0.92, 1.05), rnd,
                  bend=rnd.uniform(-0.07, 0.07), taper=rnd.uniform(0.1, 0.25), wobble=wobble, nd=nd)
        )
    return marks


def box_faces(x0: float, y0: float, x1: float, y1: float, d: float, nd: int = 2):
    """Cabinet projection, viewer above-left: depth runs up-right by d.
    Returns (top face, right face) as closed path data. House rule for the set:
    top faces are lit (outline only), right faces are shaded (solid)."""
    v = lambda *a: " ".join(f(x, nd) for x in a)  # noqa: E731
    top = f"M{v(x0, y0)}L{v(x0 + d, y0 - d)}H{f(x1 + d, nd)}L{v(x1, y0)}Z"
    right = f"M{v(x1, y0)}L{v(x1 + d, y0 - d)}V{f(y1 - d, nd)}L{v(x1, y1)}Z"
    return top, right


def circle_d(cx: float, cy: float, r: float, nd: int = 2) -> str:
    return (
        f"M{f(cx - r, nd)} {f(cy, nd)}a{f(r, nd)} {f(r, nd)} 0 1 0 {f(2 * r, nd)} 0"
        f"a{f(r, nd)} {f(r, nd)} 0 1 0 {f(-2 * r, nd)} 0Z"
    )


def svg(size: int, body: list[str], accent: list[str]) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 {size} {size}" fill="none">'
    ]
    parts += body
    if accent:
        parts.append(f'<path class="ia" fill="{PINK}" d="{"".join(accent)}"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


# --------------------------------------------------------------------------- icons
def web_development_full() -> str:
    """Parent service: Web Development. A browser window built as a solid slab, code on
    screen, pink 'pop' marks off the back corner (it's live)."""
    x0, y0, x1, y1, d = 19, 72, 105, 142, 11
    bar = 16
    sw = 2.75  # outline weight, shared by the set at 160
    top, right = box_faces(x0, y0, x1, y1, d)
    dots = "".join(circle_d(x0 + 10 + i * 9, y0 + bar / 2, 2.5) for i in range(3))
    cx, cy = (x0 + x1) / 2, (y0 + bar + y1) / 2
    code = (
        f"M{f(cx - 19)} {f(cy - 13)}L{f(cx - 32)} {f(cy)}L{f(cx - 19)} {f(cy + 13)}"
        f"M{f(cx + 7)} {f(cy - 17)}L{f(cx - 7)} {f(cy + 17)}"
        f"M{f(cx + 19)} {f(cy - 13)}L{f(cx + 32)} {f(cy)}L{f(cx + 19)} {f(cy + 13)}"
    )
    body = [
        f'<path fill="currentColor" stroke="currentColor" stroke-width="{sw}" '
        f'stroke-linejoin="round" d="{right}"/>',
        f'<path fill="currentColor" fill-rule="evenodd" d="M{x0} {y0}H{x1}V{y0 + bar}H{x0}Z{dots}"/>',
        f'<path stroke="currentColor" stroke-width="{sw}" stroke-linejoin="round" '
        f'd="M{x0} {y0}H{x1}V{y1}H{x0}Z{top}"/>',
        f'<path stroke="currentColor" stroke-width="6" stroke-linecap="round" '
        f'stroke-linejoin="round" d="{code}"/>',
    ]
    accent = burst((x1 + 4, y0 - d - 10), [-152, -111, -70, -30, 6], 16,
                   [19, 24, 25, 22, 17], width=5.4, seed=11)
    return svg(160, body, accent)


def web_development_mini() -> str:
    """24-grid redraw: no window dots, chunkier code, three fat marks."""
    x0, y0, x1, y1, d = 1.5, 11, 15, 22.5, 2.5
    bar = 2.75
    top, right = box_faces(x0, y0, x1, y1, d)
    cx, cy = (x0 + x1) / 2, (y0 + bar + y1) / 2
    code = (
        f"M{f(cx - 2.9)} {f(cy - 2.4)}L{f(cx - 5)} {f(cy)}L{f(cx - 2.9)} {f(cy + 2.4)}"
        f"M{f(cx + 1)} {f(cy - 3)}L{f(cx - 1)} {f(cy + 3)}"
        f"M{f(cx + 2.9)} {f(cy - 2.4)}L{f(cx + 5)} {f(cy)}L{f(cx + 2.9)} {f(cy + 2.4)}"
    )
    body = [
        f'<path fill="currentColor" stroke="currentColor" stroke-width="1.5" '
        f'stroke-linejoin="round" d="{right}"/>',
        f'<path fill="currentColor" d="M{x0} {y0}H{x1}V{y0 + bar}H{x0}Z"/>',
        f'<path stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" '
        f'd="M{x0} {y0}H{x1}V{y1}H{x0}Z{top}"/>',
        f'<path stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
        f'stroke-linejoin="round" d="{code}"/>',
    ]
    accent = burst((x1 + 1.6, y0 - d - 1.1), [-142, -82, -22], 2, [3.8, 4.3, 3.8],
                   width=1.7, seed=5, wobble=0.03)
    return svg(24, body, accent)


ICONS = {
    "web-development": (web_development_full, web_development_mini),
}


def main(out_dir: str) -> None:
    out = Path(out_dir)
    (out / "full").mkdir(parents=True, exist_ok=True)
    (out / "mini").mkdir(parents=True, exist_ok=True)
    for slug, (full, mini) in ICONS.items():
        (out / "full" / f"{slug}.svg").write_text(full())
        (out / "mini" / f"{slug}.svg").write_text(mini())
        print("wrote", slug)


if __name__ == "__main__":
    import sys

    main(sys.argv[1])
