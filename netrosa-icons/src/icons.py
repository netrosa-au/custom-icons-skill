"""The Netrosa sitemap icons. Each function draws one icon for a Spec (FULL or MINI)
on the shared 160 grid and returns (objects back-to-front, pink accents).

Run:  python3 icons.py <out-dir>   ->  <out-dir>/full/*.svg and <out-dir>/mini/*.svg
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from shapely.geometry import LineString, MultiLineString
from shapely.ops import unary_union

from engine import (
    FULL, MINI, Spec, arc_hop, fit_for, arrowhead, burst, curve, disc, flat, loop, marker, outline_marker,
    polar, poly, prism, rect, render, stroke_pair, twinkle, wrench_shape,
)


def ML(*lines):
    return MultiLineString([list(l) for l in lines])


# ============================================================== parent services
def web_development(S: Spec):
    rnd = random.Random(11)
    x0, y0, x1, y1, bar = (19, 72, 105, 142, 16) if S.full else (10, 74, 100, 150, 18)
    o = prism(rect(x0, y0, x1, y1), S.d)
    band = rect(x0, y0, x1, y0 + bar)
    if S.full:
        band = band.difference(unary_union([disc(x0 + 10 + i * 9, y0 + bar / 2, 2.5, S) for i in range(3)]))
    o.fills.append(band)
    cx, cy = (x0 + x1) / 2, (y0 + bar + y1) / 2
    a, b, h, s1, s2 = (19, 32, 13, 7, 17) if S.full else (19, 33, 16, 7, 20)
    o.line(ML([(cx - a, cy - h), (cx - b, cy), (cx - a, cy + h)], [(cx + s1, cy - s2), (cx - s1, cy + s2)],
              [(cx + a, cy - h), (cx + b, cy), (cx + a, cy + h)]), S.line)
    if S.full:
        acc = burst(S, (x1 + 4, y0 - S.d - 10), [-152, -111, -70, -30, 6], 16, [19, 24, 25, 22, 17], rnd)
    else:
        acc = burst(S, (x1 + 10.7, y0 - S.d - 7.3), [-142, -82, -22], 13.3, [25, 28.7, 25], rnd)
    return [o], acc


def crm_implementation(S: Spec):
    """A customer record (contact card) with pink sync arrows: systems talking to each other."""
    rnd = random.Random(23)
    if S.full:
        x0, y0, x1, y1 = 14, 72, 108, 138
        hx, hy, hr, sr = 41, 94, 10.5, 21
        lines = [(70, 95, 98), (70, 109, 93), (70, 123, 97)]
        c, r = (131, 36), 17
    else:
        x0, y0, x1, y1 = 8, 78, 104, 148
        hx, hy, hr, sr = 38, 101, 13, 25
        lines = [(66, 104, 91), (66, 124, 84)]
        c, r = (128, 40), 19
    o = prism(rect(x0, y0, x1, y1), S.d)
    face = rect(x0, y0, x1, y1)
    o.fills += [disc(hx, hy, hr, S), disc(hx, y1, sr, S).intersection(face)]
    o.line(ML(*[[(a, y), (b, y)] for a, y, b in lines]), S.line if not S.full else 5.5)
    acc = []
    for a0, a1 in ((198, 322), (18, 142)):
        pts = [polar(c, r * rnd.uniform(0.97, 1.03), a0 + (a1 - a0) * i / 6) for i in range(7)]
        acc.append(marker(S, pts, rnd, taper=0.15))
        acc += arrowhead(S, pts[-1], a1 + 90 - 8, 10 if S.full else 15, rnd, spread=38)
    return [o], acc


def custom_applications(S: Spec):
    """A phone with an app grid, and pink sparkles: something new, built for you."""
    rnd = random.Random(37)
    if S.full:
        x0, y0, x1, y1 = 34, 40, 94, 142
        ts, gap = 17, 8
        ty0 = 66
    else:
        x0, y0, x1, y1 = 18, 34, 90, 150
        ts, gap = 23, 10
        ty0 = 60
    o = prism(rect(x0, y0, x1, y1), S.d)
    cx = (x0 + x1) / 2
    tiles = [rect(cx - gap / 2 - ts + c * (ts + gap), ty0 + r * (ts + gap),
                  cx - gap / 2 + c * (ts + gap), ty0 + ts + r * (ts + gap)) for r in (0, 1) for c in (0, 1)]
    if S.full:
        o.fills.append(tiles[0])
        o.outline += [t.exterior for t in tiles[1:]]
        o.line(ML([(cx - 8, y0 + 12), (cx + 8, y0 + 12)], [(cx - 11, y1 - 13), (cx + 11, y1 - 13)]), 4.5)
        acc = twinkle(S, (125, 52), 17, 10.5, rnd) + twinkle(S, (141, 86), 9.5, 6.5, rnd, width=4.6)
    else:
        o.fills += tiles
        o.line(LineString([(cx - 12, y1 - 17), (cx + 12, y1 - 17)]), 9)
        acc = twinkle(S, (134, 46), 24, 15, rnd)
    return [o], acc


def digital_marketing(S: Spec):
    """Three rising bars and a pink trend arrow: growth."""
    rnd = random.Random(41)
    if S.full:
        xs, w, tops, base = (14, 52, 90), 24, (106, 84, 60), 142
        pts = [(16, 86), (46, 60), (66, 68), (104, 30)]
        head = 16
    else:
        xs, w, tops, base = (8, 54, 100), 26, (108, 84, 60), 148
        pts = [(10, 84), (42, 54), (64, 62), (104, 20)]
        head = 20
    objs = [prism(rect(x, t, x + w, base), S.d) for x, t in zip(xs, tops)]
    acc = [stroke_pair(S, a, b, rnd, taper=0.1) for a, b in zip(pts, pts[1:])]
    ang = math.degrees(math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0]))
    acc += arrowhead(S, pts[-1], ang, head, rnd, spread=36)
    return objs, acc


def it_support(S: Spec):
    """A laptop with a pink wrench on its screen: fixed, sorted, supported."""
    rnd = random.Random(53)
    if S.full:
        bx0, bx1, by0, by1, D = 12, 104, 128, 136, 26
        sy0, sd = 34, 8
        head, end, hr, hw = (104, 57), (62, 84), 10.5, 8
    else:
        bx0, bx1, by0, by1, D = 6, 102, 126, 140, 30
        sy0, sd = 28, 12
        head, end, hr, hw = (105, 52), (60, 78), 15, 13
    screen = prism(rect(bx0 + D, sy0, bx1 + D, by0 - D), sd)
    base = prism(rect(bx0, by0, bx1, by1), D)
    base.solid = [g.difference(rect(0, 0, 160, by0 - D)) for g in base.solid]
    if S.full:  # trackpad on the deck
        m = (bx0 + bx1) / 2 + D / 2 - 4
        base.outline.append(poly((m - 12, by0 - 5), (m + 8, by0 - 5), (m + 15, by0 - 12), (m - 5, by0 - 12)).exterior)
    w = wrench_shape(head, end, hr, hw)
    if S.full:
        acc = [outline_marker(S, w, rnd, width=4.4)]
    else:  # filled at 24px
        acc = [list(w.simplify(1.5).exterior.coords)[:-1]]
    return [screen, base], acc


# ============================================================== industries
def renewable_energy(S: Spec):
    """A tilted solar panel on legs, and a scribbled pink sun."""
    rnd = random.Random(61)
    if S.full:
        A, B, C, D_ = (14, 118), (96, 118), (122, 70), (40, 70)  # front-left, front-right, back-right, back-left
        th, cols, rows, mu, mv, g = 7, 4, 2, 0.05, 0.1, 0.035
        legs = [rect(103, 92, 109, 144), rect(25, 124, 31, 144), rect(83, 124, 89, 144)]
        sun, sr = (125, 37), 11
    else:
        A, B, C, D_ = (8, 116), (96, 116), (122, 70), (34, 70)
        th, cols, rows, mu, mv, g = 7, 3, 2, 0.07, 0.13, 0.07
        legs = [rect(101, 92, 105, 148), rect(23, 124, 27, 148)]
        sun, sr = (126, 36), 13

    def P(u, v):  # u across, v from front edge to back edge
        return (A[0] + u * (B[0] - A[0]) + v * (D_[0] - A[0]), A[1] + u * (B[1] - A[1]) + v * (D_[1] - A[1]))

    panel = prism(poly(A, B, C, D_), th, v=(0, th))
    cw = (1 - 2 * mu - (cols - 1) * g) / cols
    ch = (1 - 2 * mv - (rows - 1) * g * 1.6) / rows
    for r in range(rows):
        for c in range(cols):
            u0, v0 = mu + c * (cw + g), mv + r * (ch + g * 1.6)
            panel.fills.append(poly(P(u0, v0), P(u0 + cw, v0), P(u0 + cw, v0 + ch), P(u0, v0 + ch)))
    if S.full:
        objs = [prism(legs[0], S.d * 0.4), prism(legs[2], S.d * 0.4), panel, prism(legs[1], S.d * 0.4)]
        acc = [loop(S, sun, sr, rnd, start=-120, turn=375)]
        acc += burst(S, sun, [-165, -120, -75, -30, 15, 60], sr + 8, [8, 9, 10, 9, 8, 7], rnd, width=4.8)
    else:  # thin solid legs, and a filled sun
        objs = [flat(legs[0], solid=True), panel, flat(legs[1], solid=True)]
        acc = [list(disc(*sun, sr).exterior.coords)[:-1:3]]
        acc += burst(S, sun, [-165, -105, -45], sr + 8, [9, 9.5, 9], rnd)
    return objs, acc


def _heart(c, s, t0=0.05, t1=2 * math.pi + 0.3, n=22):
    pts = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        pts.append((c[0] + s * 16 * math.sin(t) ** 3,
                    c[1] + 2.5 * s - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    return pts


def healthcare(S: Spec):
    """A medical cross, and a pink hand-drawn heart."""
    rnd = random.Random(71)
    if S.full:
        cx, cy, t, s = 61, 96, 17, 50
        hc, hs = (125, 37), 0.95
    else:
        cx, cy, t, s = 58, 98, 21, 50
        hc, hs = (128, 38), 1.25
    cross = poly((cx - t, cy - s), (cx + t, cy - s), (cx + t, cy - t), (cx + s, cy - t), (cx + s, cy + t),
                 (cx + t, cy + t), (cx + t, cy + s), (cx - t, cy + s), (cx - t, cy + t), (cx - s, cy + t),
                 (cx - s, cy - t), (cx - t, cy - t))
    o = prism(cross, S.d)
    if S.full:
        acc = [marker(S, _heart(hc, hs), rnd, taper=0.15)]
    else:  # at 24px a filled heart reads; an outlined one closes up
        acc = [_heart(hc, hs, 0, 2 * math.pi, 28)[:-1]]
    return [o], acc


def trades_field_services(S: Spec):
    """A toolbox, and a pink location pin: we come to you."""
    rnd = random.Random(83)
    if S.full:
        x0, y0, x1, y1, seam = 14, 86, 108, 140, 101
        latch = rect(54, 95, 68, 108)
        ho, hi, hd = (46, 58, 84), (54, 66, 76), 5
        pc, pr = (131, 33), 11
    else:
        x0, y0, x1, y1, seam = 8, 90, 104, 148, 110
        latch = rect(48, 100, 64, 120)
        ho, hi, hd = (36, 56, 84), (50, 70, 70), 9
        pc, pr = (130, 36), 15
    box = prism(rect(x0, y0, x1, y1), S.d)
    box.outline.append(LineString([(x0, seam), (x1, seam)]))
    box.fills.append(latch)
    hb = y0 - S.d / 2  # handle stands mid-way across the lid
    handle = prism(rect(ho[0], ho[1], ho[2], hb).difference(rect(hi[0], hi[1], hi[2], hb + 1)), hd)
    tip = (pc[0], pc[1] + pr * 2.55)
    ring = [polar(pc, pr, a) for a in (150, 185, 225, 270, 315, 355, 30)]
    acc = [marker(S, [tip] + ring + [tip], rnd, taper=0.1)]
    if S.full:
        acc.append([polar(pc, 3.6, a) for a in range(0, 360, 30)])
    return [box, handle], acc


def insurance(S: Spec):
    """A shield, and a pink tick: covered."""
    rnd = random.Random(97)
    if S.full:
        x0, x1, top, side, tip = 22, 106, 42, 90, 148
        ck = [(42, 97), (59, 115), (93, 73)]
    else:
        x0, x1, top, side, tip = 14, 106, 40, 88, 150
        ck = [(34, 96), (56, 120), (96, 70)]
    mid = (x0 + x1) / 2
    shield = poly(*([(x0, top), (x1, top), (x1, side)] + curve((x1, side), (x1, tip - 22), (mid, tip), 12)[1:]
                    + curve((mid, tip), (x0, tip - 22), (x0, side), 12)[1:]))
    o = prism(shield, S.d)
    if S.full:
        o.outline.append(shield.buffer(-10, join_style="mitre").exterior)
    acc = [stroke_pair(S, ck[0], ck[1], rnd, taper=0.05), stroke_pair(S, ck[1], ck[2], rnd, taper=0.2)]
    return [o], acc


# ============================================================== about pages
def about_us(S: Spec):
    """Our place: an office building with a pink flag on the roof."""
    rnd = random.Random(101)
    if S.full:
        x0, y0, x1, y1 = 36, 66, 112, 144
        wins = [rect(x, y, x + 12, y + 12) for y in (80, 100) for x in (48, 68, 88)]
        door = rect(66, 120, 82, 144)
        pole = (80, 60, 16)
    else:
        x0, y0, x1, y1 = 30, 70, 114, 150
        wins = [rect(x, 86, x + 18, 102) for x in (46, 78)]
        door = rect(63, 114, 81, 150)
        pole = (78, 62, 12)
    o = prism(rect(x0, y0, x1, y1), S.d)
    o.fills += wins + [door]
    px, pb, pt = pole
    acc = [stroke_pair(S, (px, pb), (px, pt), rnd, taper=0.05)]
    flag = [(px, pt + 2), (px + 13, pt - 3), (px + 25, pt + 4), (px + 37, pt)]
    flag += [(px + 36, pt + 13), (px + 35, pt + 25), (px + 23, pt + 29), (px + 12, pt + 21), (px + 1, pt + 25)]
    if S.full:
        acc.append(marker(S, flag, rnd, taper=0.15))
    else:
        acc.append(flag[:4] + flag[4:])
    return [o], acc


def _figure(cx, top, hr, bw, bottom, S, d, hd):
    head = prism(disc(cx, top + hr, hr, S), hd, solid_all=True)
    shoulders_y = top + 2 * hr + hr * 0.45
    body_shape = disc(cx, shoulders_y + bw / 2, bw / 2, S).intersection(rect(0, 0, 160, shoulders_y + bw / 2))
    body_shape = body_shape.union(rect(cx - bw / 2, shoulders_y + bw / 2 - 0.5, cx + bw / 2, bottom))
    return prism(body_shape, d), head


def our_team(S: Spec):
    """Two of us, side by side, with a pink pop of energy."""
    rnd = random.Random(113)
    if S.full:
        back = _figure(103, 42, 12, 50, 138, S, S.d, 5)
        front = _figure(57, 54, 13.5, 58, 146, S, S.d, 5)
        acc = burst(S, (128, 30), [-160, -115, -70, -25], 12, [12, 15, 15, 12], rnd)
        return [*back, *front], acc
    # mini: the one behind is a solid silhouette, the one in front an outline with a gap round it
    bb, bh = _figure(110, 40, 14, 52, 138, S, 0.1, 0.1)
    fb, fh = _figure(54, 46, 17, 66, 150, S, S.d * 0.8, 0.1)
    bb, bh, fh = flat(bb.sil, solid=True), flat(bh.sil, solid=True), flat(fh.sil, solid=True)
    bh.gap = 7
    fb.gap = fh.gap = 9
    acc = burst(S, (128, 30), [-140, -82, -25], 9, [14, 14.5, 14], rnd)
    return [bb, bh, fb, fh], acc


def our_process(S: Spec):
    """Steps, and a pink arrow hopping up them: how we work, one stage at a time."""
    rnd = random.Random(127)
    if S.full:
        x, w, r, base, top = 20, 34, 26, 138, 60
        hops = [arc_hop((31, 90), (64, 65), 15), arc_hop((73, 61), (106, 37), 15)]
        head = 12
    else:
        x, w, r, base, top = 12, 36, 28, 148, 64
        hops = [arc_hop((24, 94), (100, 38), 26)]
        head = 18
    pts = [(x, base), (x, base - r)]
    for i in range(1, 3):
        pts += [(x + i * w, base - i * r), (x + i * w, base - (i + 1) * r)]
    pts += [(x + 3 * w, base - 3 * r), (x + 3 * w, base)]
    o = prism(poly(*pts), S.d)
    acc = []
    for h in hops:
        acc.append(marker(S, h, rnd, taper=0.12))
    last = hops[-1]
    ang = math.degrees(math.atan2(last[-1][1] - last[-2][1], last[-1][0] - last[-2][0]))
    acc += arrowhead(S, last[-1], ang, head, rnd, spread=38)
    return [o], acc


def contact(S: Spec):
    """An envelope on its way: pink speed lines behind it."""
    rnd = random.Random(131)
    if S.full:
        x0, y0, x1, y1 = 44, 58, 134, 120
        speed = [(16, 74, 36), (6, 89, 36), (14, 104, 36)]
    else:
        x0, y0, x1, y1 = 36, 56, 130, 124
        speed = [(14, 76, 26), (6, 98, 26), (16, 120, 26)]
    o = prism(rect(x0, y0, x1, y1), S.d)
    o.outline.append(LineString([(x0, y0), ((x0 + x1) / 2, y0 + (y1 - y0) * 0.56), (x1, y0)]))
    acc = [stroke_pair(S, (a, y), (b, y + rnd.uniform(-1.5, 1.5)), rnd, taper=0.3) for a, y, b in speed]
    return [o], acc


# ============================================================== manifest
ICONS = {
    # slug: (draw function, group, title)
    "web-development": (web_development, "service", "Web development"),
    "crm-implementation": (crm_implementation, "service", "CRM implementation"),
    "custom-applications": (custom_applications, "service", "Custom applications"),
    "digital-marketing": (digital_marketing, "service", "Digital marketing"),
    "it-support": (it_support, "service", "IT support"),
    "renewable-energy": (renewable_energy, "industry", "Renewable energy"),
    "healthcare": (healthcare, "industry", "Healthcare"),
    "trades-field-services": (trades_field_services, "industry", "Trades & field services"),
    "insurance": (insurance, "industry", "Insurance"),
    "about-us": (about_us, "about", "About us"),
    "our-team": (our_team, "about", "Our team"),
    "our-process": (our_process, "about", "Our process"),
    "contact": (contact, "about", "Contact"),
}


def report_fit(slug, S, objs, acc):
    a, bx, by = fit_for(S, objs, acc)
    if (a, bx, by) != (1, 0, 0):
        print(f"  fit {slug} [{'full' if S.full else 'mini'}]: scale {a:.3f}, shift {bx:+.1f},{by:+.1f}")


def main(out_dir: str, only: list[str] | None = None) -> None:
    out = Path(out_dir)
    for spec, sub in ((FULL, "full"), (MINI, "mini")):
        (out / sub).mkdir(parents=True, exist_ok=True)
        for slug, (fn, _, _) in ICONS.items():
            if only and slug not in only:
                continue
            objs, acc = fn(spec)
            (out / sub / f"{slug}.svg").write_text(render(spec, objs, acc))
            report_fit(slug, spec, objs, acc)
    (out / "icons.json").write_text(json.dumps(
        [{"slug": s, "group": g, "title": t} for s, (_, g, t) in ICONS.items()], indent=2) + "\n")
    print("wrote", len(only or ICONS), "icons x 2 sizes to", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or None)
