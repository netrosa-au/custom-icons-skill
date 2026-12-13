"""Drawing engine for the Netrosa icon set.

House style (from the supplied cart / click / calendar / gear references, in Netrosa colours):
  * Objects are prisms in cabinet projection, viewer above-left: depth runs up-right.
    Faces turned to the viewer are thin outlines; top faces are lit (outline only);
    right-hand faces are in shade (solid). Corners are square, like the brand.
  * Everything structural is currentColor, so the icon follows the text colour.
  * One hand-drawn accent per icon: tapered marker strokes in Netrosa pink, in a single
    path with class "ia" so the site's `.icon .ia` rule can swap it for pink-on-dark.
  * Faces are never filled white: the background shows through, on light or dark.

All geometry is authored on a 160 grid. A Spec scales it to the output size and sets the
stroke, depth and marker weights for that size, so the mini (24) is a re-weighted drawing,
not a shrunk one.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from shapely.geometry import (
    GeometryCollection,
    LinearRing,
    LineString,
    MultiLineString,
    MultiPolygon,
    Point,
    Polygon,
    box,
)
from shapely.geometry.polygon import orient
from shapely.ops import linemerge, unary_union

PINK = "#db2777"
EMPTY = GeometryCollection()


@dataclass(frozen=True)
class Spec:
    full: bool
    size: int  # output canvas in px
    k: float  # 160-grid -> output scale
    sw: float  # outline weight (160 grid)
    d: float  # extrusion depth (160 grid)
    mark: float  # marker width (160 grid)
    line: float  # bold detail line weight (160 grid)
    wobble: float  # marker edge unevenness


FULL = Spec(True, 160, 1.0, 2.75, 11, 5.4, 6, 0.09)
MINI = Spec(False, 24, 0.15, 10, 16, 11.5, 10.5, 0.03)


# --------------------------------------------------------------------------- numbers
def fmt(v: float, nd: int = 2) -> str:
    s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def polar(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


# --------------------------------------------------------------------------- shapes
def rect(x0, y0, x1, y1) -> Polygon:
    return box(x0, y0, x1, y1)


def disc(cx, cy, r, S: Spec | None = None) -> Polygon:
    px = r * (S.k if S else 1)
    q = max(4, min(16, int(1.5 * math.sqrt(max(px, 1))) + 3))
    return Point(cx, cy).buffer(r, quad_segs=q)


def poly(*pts) -> Polygon:
    return Polygon(pts)


def curve(p0, c, p1, n=10):
    """Quadratic Bezier sampled to n+1 points (for polygon outlines)."""
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        out.append((mt * mt * p0[0] + 2 * mt * t * c[0] + t * t * p1[0],
                    mt * mt * p0[1] + 2 * mt * t * c[1] + t * t * p1[1]))
    return out


def _polys(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, (MultiPolygon, GeometryCollection)):
        return [p for sub in g.geoms for p in _polys(sub)]
    return []


def _lines(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, (LineString, LinearRing)):
        return [g]
    if isinstance(g, (MultiLineString, GeometryCollection)):
        return [p for sub in g.geoms for p in _lines(sub)]
    return []


# --------------------------------------------------------------------------- 3D objects
@dataclass
class Obj:
    """One opaque thing in the scene. Later objects sit in front of earlier ones."""

    sil: object = EMPTY  # silhouette, used to hide whatever is behind it
    gap: float = 0.01  # extra clearance cut around the silhouette (separates dark shapes)
    solid: list = field(default_factory=list)  # shaded faces: fill + outline stroke
    outline: list = field(default_factory=list)  # lines at outline weight
    fills: list = field(default_factory=list)  # detail fills, no stroke
    lines: list = field(default_factory=list)  # (geometry, width): bold detail lines

    def line(self, geom, width):
        self.lines.append((geom, width))
        return self


def prism(front: Polygon, d: float, solid_all: bool = False, v=None) -> Obj:
    """Extrude `front` by d up-right (or along v). Edges whose outward normal faces up
    become lit faces (outlined); edges facing right or down become shaded faces (solid)."""
    vx, vy = (d, -d) if v is None else v
    front = orient(front.buffer(0), 1.0)
    coords = list(front.exterior.coords)
    lit, solid = [], []
    for p, q in zip(coords, coords[1:]):
        ex, ey = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(ex, ey)
        if ln < 1e-9:
            continue
        nx, ny = ey / ln, -ex / ln  # outward normal (exterior is CCW)
        if nx * vx + ny * vy <= 1e-6:  # facing away from the extrusion
            continue
        quad = Polygon([p, q, (q[0] + vx, q[1] + vy), (p[0] + vx, p[1] + vy)]).buffer(1e-6)
        (lit if (-ny >= nx and not solid_all) else solid).append(quad)
    solid_r = unary_union(solid).difference(front) if solid else EMPTY
    lit_r = unary_union(lit).difference(front).difference(solid_r) if lit else EMPTY
    o = Obj()
    o.sil = unary_union([front, solid_r, lit_r])
    o.solid = [solid_r]
    o.outline = [front.exterior] + [p.exterior for p in _polys(lit_r)]
    return o


def flat(geom, *, solid=False) -> Obj:
    """A 2D piece in the scene (a pole, a plate): solid shape or outlined shape."""
    o = Obj(sil=geom)
    if solid:
        o.solid = [geom]
    else:
        o.outline = [p.exterior for p in _polys(geom)]
    return o


# --------------------------------------------------------------------------- markers
def _catmull_open(pts, n):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * (2 * p1[a] + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2
                       + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t3)
                for a in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _resample(pl, n):
    seg = [math.dist(a, b) for a, b in zip(pl, pl[1:])]
    total = sum(seg)
    out, acc, i = [], 0.0, 0
    for j in range(n + 1):
        target = total * j / n
        while i < len(seg) - 1 and acc + seg[i] < target:
            acc += seg[i]
            i += 1
        t = 0 if seg[i] == 0 else (target - acc) / seg[i]
        a, b = pl[i], pl[i + 1]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out, total


def marker(S: Spec, pts, rnd: random.Random, width: float | None = None,
           taper: float | None = None, bend: float = 0.0, lens: bool = False):
    """A hand-drawn marker stroke along a smooth line through pts. Returns outline points.
    Near-even width with round ends, a softly uneven edge, thinning as the pen lifts."""
    width = S.mark if width is None else width
    taper = rnd.uniform(0.1, 0.25) if taper is None else taper
    pts = list(pts)
    if len(pts) == 2 and bend:
        (x0, y0), (x1, y1) = pts
        L = math.dist(pts[0], pts[1])
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        pts = [pts[0], ((x0 + x1) / 2 + nx * bend * L, (y0 + y1) / 2 + ny * bend * L), pts[1]]
    dense = _catmull_open(pts, 12) if len(pts) > 2 else pts
    rough_len = sum(math.dist(a, b) for a, b in zip(dense, dense[1:]))
    n = max(6, min(44, int(rough_len * S.k / 3.5) + 5))
    cl, L = _resample(dense, n)
    ph1, ph2 = rnd.uniform(0, 6.283), rnd.uniform(0, 6.283)
    cyc = 1 + L / 70
    left, right, frames = [], [], []
    for i, (x, y) in enumerate(cl):
        a, b = cl[max(0, i - 1)], cl[min(len(cl) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        tl = math.hypot(tx, ty) or 1
        tx, ty = tx / tl, ty / tl
        t = i / n
        noise = 0.6 * math.sin(6.283 * cyc * t + ph1) + 0.4 * math.sin(6.283 * 2.3 * cyc * t + ph2)
        hw = width / 2 * (1 - taper * t) * (1 + S.wobble * noise)
        if lens:  # pointed at both ends, full in the middle
            hw = width / 2 * max(0.0, 4 * t * (1 - t)) ** 0.7
        frames.append((x, y, tx, ty, hw))
        left.append((x - ty * hw, y + tx * hw))
        right.append((x + ty * hw, y - tx * hw))

    def cap(fr, sign):
        x, y, tx, ty, hw = fr
        lx, ly = -ty, tx
        out = []
        for kk in (1, 2, 3):
            a = math.pi * kk / 4
            ca, sa = math.cos(a), math.sin(a)
            out.append((x + hw * (lx * ca + sign * tx * sa), y + hw * (ly * ca + sign * ty * sa)))
        return out

    return left + cap(frames[-1], +1) + right[::-1] + cap(frames[0], -1)[::-1]


def stroke_pair(S, a, b, rnd, **kw):
    return marker(S, [a, b], rnd, bend=rnd.uniform(-0.06, 0.06), **kw)


def burst(S, origin, angles, r0, lengths, rnd, width=None):
    """Radiating 'pop' marks, unevenly placed like the references."""
    out = []
    for a, ln in zip(angles, lengths):
        a += rnd.uniform(-5, 5)
        rs = r0 * rnd.uniform(0.92, 1.08)
        out.append(stroke_pair(S, polar(origin, rs, a), polar(origin, rs + ln, a), rnd,
                               width=(width or S.mark) * rnd.uniform(0.92, 1.05)))
    return out


def arrowhead(S, tip, toward_deg, length, rnd, spread=34, width=None):
    """Two quick strokes drawn back from the tip; toward_deg is the arrow's direction."""
    back = toward_deg + 180
    return [stroke_pair(S, tip, polar(tip, length * rnd.uniform(0.9, 1.05), back + s * spread
                                      + rnd.uniform(-4, 4)), rnd, width=width, taper=0.25)
            for s in (-1, 1)]


def twinkle(S, c, h, w, rnd, width=None):
    """A sparkle: a tall and a short pointed stroke crossing."""
    tilt = rnd.uniform(-6, 6)
    width = (width or S.mark) * 1.35
    return [marker(S, [polar(c, h, -90 + tilt), polar(c, h, 90 + tilt)], rnd, width=width, lens=True),
            marker(S, [polar(c, w, 180 + tilt), polar(c, w, tilt)], rnd, width=width * 0.85, lens=True)]


def arc_hop(s, e, h, n=8):
    """Points along a hop from s to e that rises h above the straight line."""
    return [(s[0] + (e[0] - s[0]) * i / n, s[1] + (e[1] - s[1]) * i / n - h * math.sin(math.pi * i / n))
            for i in range(n + 1)]


def wrench_shape(head, end, head_r, handle_w, S=None):
    """Open-ended wrench silhouette: round head with a U-shaped jaw, straight handle."""
    from shapely import affinity
    ang = math.degrees(math.atan2(end[1] - head[1], end[0] - head[0]))
    shape = Point(head).buffer(head_r, quad_segs=6).union(
        LineString([head, end]).buffer(handle_w / 2, quad_segs=4))
    notch = box(head[0] - head_r * 1.3, head[1] - head_r * 0.36, head[0] - head_r * 0.05, head[1] + head_r * 0.36)
    notch = affinity.rotate(notch, ang, origin=head)
    return shape.difference(notch)


def outline_marker(S, shape, rnd, width=None, tol=1.2):
    """A marker that traces around a shape and overlaps where it started."""
    pts = list(shape.simplify(tol).exterior.coords)[:-1]
    return marker(S, pts + pts[:2], rnd, width=width, taper=0.05)


def loop(S, c, r, rnd, start=-110, turn=380, squash=1.0, width=None, steps=14):
    """A scribbled circle that overshoots where it started."""
    pts = []
    for i in range(steps + 1):
        a = start + turn * i / steps
        rr = r * (1 + 0.05 * math.sin(i * 1.7 + rnd.uniform(0, 1))) * (1 + 0.06 * i / steps)
        x, y = polar((0, 0), rr, a)
        pts.append((c[0] + x, c[1] + y * squash))
    return marker(S, pts, rnd, width=width, taper=0.15)


# --------------------------------------------------------------------------- output
def _smooth_closed(pts, k, nd, fit=(1, 0, 0)):
    a, bx, by = fit
    pts = [(a * x + bx, a * y + by) for x, y in pts]
    n = len(pts)
    out = [f"M{fmt(pts[0][0] * k, nd)} {fmt(pts[0][1] * k, nd)}"]
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append("C" + " ".join(fmt(v * k, nd) for v in (*c1, *c2, *p2)))
    return "".join(out) + "Z"


def _xy(x, y, k, nd, fit):
    a, bx, by = fit
    return f"{fmt((a * x + bx) * k, nd)} {fmt((a * y + by) * k, nd)}"


def _poly_d(geoms, k, nd, fit=(1, 0, 0)):
    out = []
    for g in geoms:
        for p in _polys(g):
            p = p.simplify(0.02)
            if p.area < 0.5:
                continue
            for ring in (p.exterior, *p.interiors):
                cs = list(ring.coords)[:-1]
                out.append("M" + "L".join(_xy(x, y, k, nd, fit) for x, y in cs) + "Z")
    return "".join(out)


def _line_d(geoms, k, nd, fit=(1, 0, 0)):
    out = []
    for g in geoms:
        ls = _lines(g)
        if not ls:
            continue
        merged = linemerge(ls) if len(ls) > 1 else ls[0]
        for l in _lines(merged):
            l = l.simplify(0.02)
            cs = list(l.coords)
            if len(cs) < 2 or l.length < 0.3:
                continue
            closed = math.dist(cs[0], cs[-1]) < 1e-6
            if closed:
                cs = cs[:-1]
            out.append("M" + "L".join(_xy(x, y, k, nd, fit) for x, y in cs)
                       + ("Z" if closed else ""))
    return "".join(out)


def _hide(g, occ):
    if occ is None or occ.is_empty:
        return g
    return g.difference(occ)


def ink_bounds(S: Spec, objs: list[Obj], accents: list):
    """Extent of everything drawn, strokes included (160 grid)."""
    xs, ys = [], []
    for o in objs:
        if not o.sil.is_empty:
            x0, y0, x1, y1 = o.sil.bounds
            xs += [x0 - S.sw / 2, x1 + S.sw / 2]
            ys += [y0 - S.sw / 2, y1 + S.sw / 2]
    for m in _marks(accents):
        xs += [p[0] for p in m]
        ys += [p[1] for p in m]
    return min(xs), min(ys), max(xs), max(ys)


def _marks(accents):
    out = []
    for a in accents:
        if a and isinstance(a[0], tuple):
            out.append(a)
        else:
            out.extend(a)
    return out


def margin(S: Spec) -> float:
    """Clear space kept inside the canvas, on the 160 grid: 2px at 160, 0.5px at 24."""
    return (2.0 if S.full else 0.5) / S.k


def fit_for(S: Spec, objs, accents):
    """Uniform scale + shift (about the canvas centre) that brings overflowing ink inside
    the margin. Identity when the drawing already fits. Stroke weights are unchanged."""
    x0, y0, x1, y1 = ink_bounds(S, objs, accents)
    lo, hi = margin(S), 160 - margin(S)
    if x0 >= lo and y0 >= lo and x1 <= hi and y1 <= hi:
        return (1, 0, 0)
    a = min(1.0, (hi - lo) / (x1 - x0), (hi - lo) / (y1 - y0))
    w, h = (x1 - x0) * a, (y1 - y0) * a
    # keep the drawing where it was as far as possible, only pushing it inside
    nx0 = min(max(80 + (x0 - 80) * a, lo), hi - w)
    ny0 = min(max(80 + (y0 - 80) * a, lo), hi - h)
    return (a, nx0 - a * x0, ny0 - a * y0)


def render(S: Spec, objs: list[Obj], accents: list) -> str:
    k, nd = S.k, 2
    fit = fit_for(S, objs, accents)
    solids, fills, outlines, lines = [], [], [], {}
    for i, o in enumerate(objs):
        nearer = [p.sil.buffer(p.gap) for p in objs[i + 1:] if not p.sil.is_empty]
        occ = unary_union(nearer) if nearer else None
        solids += [_hide(g, occ) for g in o.solid]
        fills += [_hide(g, occ) for g in o.fills]
        outlines += [_hide(g, occ) for g in o.outline]
        for g, w in o.lines:
            lines.setdefault(w, []).append(_hide(g, occ))

    sw = fmt(S.sw * k, 3)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{S.size}" height="{S.size}" '
        f'viewBox="0 0 {S.size} {S.size}" fill="none">'
    ]
    d = _poly_d(solids, k, nd, fit)
    if d:
        parts.append(f'<path fill="currentColor" stroke="currentColor" stroke-width="{sw}" '
                     f'stroke-linejoin="round" d="{d}"/>')
    d = _poly_d(fills, k, nd, fit)
    if d:
        parts.append(f'<path fill="currentColor" d="{d}"/>')
    d = _line_d(outlines, k, nd, fit)
    if d:
        parts.append(f'<path stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" '
                     f'stroke-linejoin="round" d="{d}"/>')
    for w, gs in lines.items():
        d = _line_d(gs, k, nd, fit)
        if d:
            parts.append(f'<path stroke="currentColor" stroke-width="{fmt(w * k, 3)}" '
                         f'stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')
    if accents:
        d = "".join(_smooth_closed(p, k, nd, fit) for p in _marks(accents))
        parts.append(f'<path class="ia" fill="{PINK}" d="{d}"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
