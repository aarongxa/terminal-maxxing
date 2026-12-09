"""ASCII punctuation, math/coding symbols, arrows, and Latin-1 diacritics for Kestrel Mono.

All programming operators (+, -, =, <, >, ~, *, :, |) share a disciplined optical
operator axis (OP_Y = 335) so expressions and ligatures align cleanly across lines.
"""

from __future__ import annotations
import math
import pathops
from .metrics import StyleConfig
from . import geom as G

OP_Y = 335.0  # Shared optical axis for coding operators


def _finish(p: pathops.Path, s: StyleConfig, allow_italic: bool = True) -> pathops.Path:
    p = pathops.simplify(p, fix_winding=True)
    if allow_italic and s.is_italic:
        p = G.shear_italic(p, s.slant, pivot_y=s.x_height * 0.5)
    return p


def build_notdef(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap = s.cap_height
    t = s.hair * 0.85
    frame = G.diff(G.rect(L, 0.0, R, cap), G.rect(L + t, t, R - t, cap - t))
    d1 = G.diag_bar(L + t, t, R - t, cap - t, t * 0.75, "perp")
    d2 = G.diag_bar(L + t, cap - t, R - t, t, t * 0.75, "perp")
    return G.intersect(G.union_all([frame, d1, d2]), G.rect(L, 0.0, R, cap))


def build_exclam(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    sv = s.sv
    dot_d = sv * 1.44
    dot_p = G.dot(mx, dot_d * 0.5 - 4.0, dot_d)
    # Subtle tapered stem (slightly wider at top than bottom)
    stem_p = G.polygon([
        (mx - sv * 0.54, s.cap_height),
        (mx + sv * 0.54, s.cap_height),
        (mx + sv * 0.42, dot_d + 92.0),
        (mx - sv * 0.42, dot_d + 92.0),
    ])
    return _finish(G.union_all([stem_p, dot_p]), s)


def build_quotedbl(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    cap = s.cap_height
    w = s.sv * 0.90
    gap = 92.0
    parts = []
    for dx in (-gap, gap):
        parts.append(G.polygon([
            (mx + dx - w * 0.52, cap + 10.0),
            (mx + dx + w * 0.52, cap + 10.0),
            (mx + dx + w * 0.36, cap - 245.0),
            (mx + dx - w * 0.36, cap - 245.0),
        ]))
    return _finish(G.union_all(parts), s)


def build_quotesingle(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    cap = s.cap_height
    w = s.sv * 0.96
    p = G.polygon([
        (mx - w * 0.54, cap + 10.0),
        (mx + w * 0.54, cap + 10.0),
        (mx + w * 0.36, cap - 250.0),
        (mx - w * 0.36, cap - 250.0),
    ])
    return _finish(p, s)


def build_numbersign(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 10.0, s.advance - (s.wide_bearing + 10.0)
    mx = s.mid_x
    cap = s.cap_height
    sv = s.sv * 0.88
    sh = s.sh * 0.92
    # Two slightly tilted vertical bars + two crisp horizontal bars
    dx = 36.0
    sep = 96.0
    v1 = G.diag_bar(mx - sep - dx, 18.0, mx - sep + dx, cap - 18.0, sv, "horizontal")
    v2 = G.diag_bar(mx + sep - dx, 18.0, mx + sep + dx, cap - 18.0, sv, "horizontal")
    h1 = G.bar(L + 10.0, R, cap * 0.65, sh)
    h2 = G.bar(L, R - 10.0, cap * 0.34, sh)
    return _finish(G.union_all([v1, v2, h1, h2]), s)


def build_dollar(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 10.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv * 0.94, s.sh * 0.94
    # Slightly compact S inside cap height + vertical bar piercing top and bottom
    y_top = cap - 24.0
    y_bot = 24.0
    mid_y = cap * 0.50
    top_c = y_top + ov - sh * 0.5
    bot_c = y_bot - ov + sh * 0.5
    xl = L + sv * 0.5
    xr = R - sv * 0.5

    cl = G.cubic_chain(
        (xr - 8.0, y_top - 130.0),
        [
            ((xr - 8.0, top_c - 8.0), (mx + 120.0, top_c), (mx - 4.0, top_c)),
            ((mx - 120.0, top_c), (xl + 10.0, top_c - 14.0), (xl + 10.0, mid_y + 125.0)),
            ((xl + 10.0, mid_y + 28.0), (xl + 50.0, mid_y + 14.0), (mx + 4.0, mid_y)),
            ((xr - 48.0, mid_y - 16.0), (xr, mid_y - 34.0), (xr, bot_c + 130.0)),
            ((xr, bot_c + 14.0), (mx + 128.0, bot_c), (mx + 2.0, bot_c)),
            ((mx - 128.0, bot_c), (xl, bot_c + 14.0), (xl, y_bot + 145.0)),
        ],
    )
    s_body = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    bar_v = G.stem(mx, -88.0, cap + 88.0, s.hair * 1.05)
    return _finish(G.union_all([s_body, bar_v]), s)


def build_percent(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    cap = s.cap_height
    t = s.hair * 1.08
    slash = G.diag_bar(L + 46.0, -10.0, R - 46.0, cap + 10.0, t, "horizontal")
    r_out = 102.0
    ring_sv = s.sv * 0.78
    ring_sh = s.sh * 0.78
    tl = G.oval_ring(L, cap - 2.0 * r_out, L + 2.0 * r_out, cap, ring_sv, ring_sh, rx=r_out * 0.92, ry=r_out * 0.92, k=s.super_k)
    br = G.oval_ring(R - 2.0 * r_out, 0.0, R, 2.0 * r_out, ring_sv, ring_sh, rx=r_out * 0.92, ry=r_out * 0.92, k=s.super_k)
    return _finish(G.union_all([slash, tl, br]), s)


def build_ampersand(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 8.0, s.advance - (s.wide_bearing + 8.0)
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv * 0.92, s.sh * 0.90
    # Classic coding ampersand: crisp upper loop, generous lower belly, clean diagonal tail
    # Upper loop center around (265, 565)
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    cl = G.cubic_chain(
        (R - 22.0, 0.0),
        [
            # Diagonal up-left from bottom-right foot to left side of upper loop
            ((R - 115.0, 125.0), (L + 105.0, 395.0), (L + 95.0, 565.0)),
            # Top arch of upper loop
            ((L + 95.0, top_y - 12.0), (L + 165.0, top_y), (L + 225.0, top_y)),
            ((L + 295.0, top_y), (L + 345.0, top_y - 18.0), (L + 345.0, 560.0)),
            # Curve down-left into generous lower belly
            ((L + 345.0, 455.0), (L + 235.0, 400.0), (L + 165.0, 345.0)),
            ((L + 55.0, 265.0), (L + sv * 0.5, 225.0), (L + sv * 0.5, 165.0)),
            ((L + sv * 0.5, bot_y + 16.0), (L + 85.0, bot_y), (L + 195.0, bot_y)),
            # Sweep up to right cross-tail
            ((L + 315.0, bot_y), (R - 90.0, 95.0), (R - 25.0, 325.0)),
        ],
    )
    body = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.intersect(body, G.rect(L - 20.0, -ov - 10.0, R + 20.0, cap + ov + 10.0)), s)


def build_parenleft(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    y_top, y_bot = 770.0, -170.0
    mid_y = (y_top + y_bot) * 0.5
    sv, sh = s.sv * 0.94, s.sh * 0.94
    cl = G.cubic_chain(
        (mx + 125.0, y_top),
        [
            ((mx - 45.0, y_top - 135.0), (mx - 105.0, mid_y + 185.0), (mx - 105.0, mid_y)),
            ((mx - 105.0, mid_y - 185.0), (mx - 45.0, y_bot + 135.0), (mx + 125.0, y_bot)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP), s)


def build_parenright(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    y_top, y_bot = 770.0, -170.0
    mid_y = (y_top + y_bot) * 0.5
    sv, sh = s.sv * 0.94, s.sh * 0.94
    cl = G.cubic_chain(
        (mx - 125.0, y_top),
        [
            ((mx + 45.0, y_top - 135.0), (mx + 105.0, mid_y + 185.0), (mx + 105.0, mid_y)),
            ((mx + 105.0, mid_y - 185.0), (mx + 45.0, y_bot + 135.0), (mx - 125.0, y_bot)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP), s)


def build_bracketleft(s: StyleConfig) -> pathops.Path:
    x0 = s.mid_x - 105.0
    x1 = s.mid_x + 122.0
    y_top, y_bot = 765.0, -165.0
    sv, sh = s.sv * 0.95, s.sh * 0.96
    return _finish(G.union_all([
        G.rect(x0, y_bot, x0 + sv, y_top),
        G.rect(x0, y_top - sh, x1, y_top),
        G.rect(x0, y_bot, x1, y_bot + sh),
    ]), s)


def build_bracketright(s: StyleConfig) -> pathops.Path:
    x0 = s.mid_x - 122.0
    x1 = s.mid_x + 105.0
    y_top, y_bot = 765.0, -165.0
    sv, sh = s.sv * 0.95, s.sh * 0.96
    return _finish(G.union_all([
        G.rect(x1 - sv, y_bot, x1, y_top),
        G.rect(x0, y_top - sh, x1, y_top),
        G.rect(x0, y_bot, x1, y_bot + sh),
    ]), s)


def build_braceleft(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    y_top, y_bot = 765.0, -165.0
    mid_y = (y_top + y_bot) * 0.5
    sv, sh = s.sv * 0.90, s.sh * 0.90
    xr = mx + 128.0
    xm = mx - 18.0
    xl = mx - 145.0
    # Crisp curly brace with sharp beak at mid_y and smooth curves at top/bottom
    cl = G.cubic_chain(
        (xr, y_top - sh * 0.45),
        [
            ((xm + 12.0, y_top - sh * 0.45), (xm, y_top - 32.0), (xm, y_top - 125.0)),
            ((xm, mid_y + 120.0), (xm, mid_y + 120.0), (xm, mid_y + 105.0)),
            ((xm, mid_y + 20.0), (xm - 35.0, mid_y), (xl, mid_y)),
        ],
    )
    top_half = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    bot_half = G.mirror_y(top_half, mid_y)
    return _finish(G.union_all([top_half, bot_half]), s)


def build_braceright(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    y_top, y_bot = 765.0, -165.0
    mid_y = (y_top + y_bot) * 0.5
    sv, sh = s.sv * 0.90, s.sh * 0.90
    xl = mx - 128.0
    xm = mx + 18.0
    xr = mx + 145.0
    cl = G.cubic_chain(
        (xl, y_top - sh * 0.45),
        [
            ((xm - 12.0, y_top - sh * 0.45), (xm, y_top - 32.0), (xm, y_top - 125.0)),
            ((xm, mid_y + 120.0), (xm, mid_y + 120.0), (xm, mid_y + 105.0)),
            ((xm, mid_y + 20.0), (xm + 35.0, mid_y), (xr, mid_y)),
        ],
    )
    top_half = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    bot_half = G.mirror_y(top_half, mid_y)
    return _finish(G.union_all([top_half, bot_half]), s)


def build_asterisk(s: StyleConfig, cy: float = 475.0, radius: float = 195.0) -> pathops.Path:
    """Crisp 6-pointed programming asterisk."""
    mx = s.mid_x
    w = s.sh * 0.90
    arms = []
    for k in range(3):
        ang = math.radians(k * 60.0 + 90.0)
        dx = math.cos(ang) * radius
        dy = math.sin(ang) * radius
        arms.append(G.diag_bar(mx - dx, cy - dy, mx + dx, cy + dy, w, "perp"))
    return _finish(G.union_all(arms), s)


def build_plus(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    arm = 212.0
    t = s.sh * 1.02
    return _finish(G.union_all([
        G.bar(mx - arm, mx + arm, OP_Y, t),
        G.stem(mx, OP_Y - arm, OP_Y + arm, t),
    ]), s)


def build_hyphen(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    arm = 198.0
    return _finish(G.bar(mx - arm, mx + arm, OP_Y, s.sh * 1.02), s)


def build_endash(s: StyleConfig) -> pathops.Path:
    return _finish(G.bar(s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0), OP_Y, s.sh * 0.96), s)


def build_emdash(s: StyleConfig) -> pathops.Path:
    return _finish(G.bar(14.0, s.advance - 14.0, OP_Y, s.sh * 0.96), s)


def build_equal(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    arm = 212.0
    gap = 94.0
    t = s.sh * 1.00
    return _finish(G.union_all([
        G.bar(mx - arm, mx + arm, OP_Y + gap, t),
        G.bar(mx - arm, mx + arm, OP_Y - gap, t),
    ]), s)


def build_less(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 12.0
    h = 205.0
    t = s.sh * 1.02
    cl = G.polyline([(R, OP_Y + h), (L + 22.0, OP_Y), (R, OP_Y - h)])
    return _finish(G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), s)


def build_greater(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 12.0
    h = 205.0
    t = s.sh * 1.02
    cl = G.polyline([(L, OP_Y + h), (R - 22.0, OP_Y), (L, OP_Y - h)])
    return _finish(G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), s)


def build_period(s: StyleConfig) -> pathops.Path:
    d = s.sv * 1.56
    return _finish(G.dot(s.mid_x, d * 0.5 - 6.0, d), s)


def build_comma(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    d = s.sv * 1.50
    head = G.dot(mx + 6.0, d * 0.5 - 6.0, d)
    # Crisp tapered downward-left comma tail
    tail = G.polygon([
        (mx + 6.0 + d * 0.42, d * 0.52),
        (mx + 6.0 + d * 0.42, 8.0),
        (mx - 42.0, -158.0),
        (mx - 98.0, -142.0),
        (mx - 12.0, 22.0),
    ])
    return _finish(G.union_all([head, tail]), s)


def build_colon(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    d = s.sv * 1.50
    d1 = G.dot(mx, d * 0.5 - 6.0, d)
    d2 = G.dot(mx, s.x_height - d * 0.5 + 4.0, d)
    return _finish(G.union_all([d1, d2]), s)


def build_semicolon(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    d = s.sv * 1.50
    top_dot = G.dot(mx + 4.0, s.x_height - d * 0.5 + 4.0, d)
    head = G.dot(mx + 6.0, d * 0.5 - 6.0, d)
    tail = G.polygon([
        (mx + 6.0 + d * 0.42, d * 0.52),
        (mx + 6.0 + d * 0.42, 8.0),
        (mx - 42.0, -158.0),
        (mx - 98.0, -142.0),
        (mx - 12.0, 22.0),
    ])
    return _finish(G.union_all([top_dot, head, tail]), s)


def build_slash(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 12.0
    p = G.diag_bar(L + 22.0, -135.0, R - 22.0, 765.0, s.sd * 0.94, "horizontal")
    return _finish(p, s)


def build_backslash(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 12.0
    p = G.diag_bar(L + 22.0, 765.0, R - 22.0, -135.0, s.sd * 0.94, "horizontal")
    return _finish(p, s)


def build_bar(s: StyleConfig) -> pathops.Path:
    return _finish(G.stem(s.mid_x, -170.0, 775.0, s.sv * 0.92), s)


def build_question(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 12.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = cap + ov - sh * 0.5
    xr = R - sv * 0.5
    xl = L + sv * 0.5
    dot_d = sv * 1.46
    dot_p = G.dot(mx, dot_d * 0.5 - 4.0, dot_d)
    cl = G.cubic_chain(
        (xl + 10.0, cap - 175.0),
        [
            ((xl + 10.0, top_y - 10.0), (mx - 125.0, top_y), (mx + 2.0, top_y)),
            ((mx + 128.0, top_y), (xr, top_y - 16.0), (xr, cap - 172.0)),
            ((xr, cap - 285.0), (mx + 85.0, 345.0), (mx, 295.0)),
            ((mx, 245.0), (mx, 225.0), (mx, dot_d + 92.0)),
        ],
    )
    hook = G.stroke_aniso(cl, sv * 0.96, sh * 0.96, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.union_all([hook, dot_p]), s)


def build_at(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 4.0, s.advance - (s.wide_bearing - 4.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sh, thin = s.sv * 0.78, s.sh * 0.78, s.thin * 0.88
    k = s.super_k

    # Outer open wrap ring spanning -110 to 720
    y0, y1 = -105.0, 715.0
    outer_ring = G.oval_ring(L, y0, R, y1, sv, sh, rx=235.0, ry=265.0, k=k)
    # Cut bottom-right exit cleanly
    cut = G.rect(mx + 60.0, y0 - 20.0, R + 40.0, 145.0)
    wrap = G.diff(outer_ring, cut)

    # Inner lowercase 'a' loop
    il, ir = L + sv + 52.0, R - sv - 52.0
    iy0, iy1 = 138.0, 505.0
    inner_a = G.oval_ring(il, iy0, ir, iy1, sv * 0.96, sh * 0.94, rx=115.0, ry=115.0, k=k)
    # Right connector stem of inner 'a' curving smoothly to outer ring
    conn_cl = G.cubic_chain(
        (ir - sv * 0.48, iy1 - 22.0),
        [
            ((ir - sv * 0.48, iy0 + 80.0), (ir - sv * 0.48, iy0 + 18.0), (ir + 28.0, iy0 + 18.0)),
            ((R - sv * 0.5, iy0 + 18.0), (R - sv * 0.5, iy0 + 68.0), (R - sv * 0.5, 290.0)),
        ],
    )
    conn = G.stroke_aniso(conn_cl, sv * 0.95, sh * 0.92, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.union_all([wrap, inner_a, conn]), s)


def build_asciicircum(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    L, R = s.left + 22.0, s.right - 22.0
    y_top, y_bot = 745.0, 445.0
    cl = G.polyline([(L, y_bot), (mx, y_top - 22.0), (R, y_bot)])
    return _finish(G.stroke_mono(cl, s.sh * 0.98, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), s)


def build_underscore(s: StyleConfig) -> pathops.Path:
    return _finish(G.bar(24.0, s.advance - 24.0, -142.0, s.sh * 0.98), s, allow_italic=False)


def build_grave(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    p = G.diag_bar(mx - 88.0, 748.0, mx + 76.0, 588.0, s.sv * 0.86, "horizontal")
    return _finish(p, s)


def build_asciitilde(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 8.0, s.right + 8.0
    mx = s.mid_x
    amp = 74.0
    cl = G.cubic_chain(
        (L, OP_Y - 38.0),
        [
            ((L + 58.0, OP_Y + amp + 48.0), (mx - 62.0, OP_Y + amp + 48.0), (mx, OP_Y)),
            ((mx + 62.0, OP_Y - amp - 48.0), (R - 58.0, OP_Y - amp - 48.0), (R, OP_Y + 38.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, s.sv * 0.92, s.sh * 0.98, cap=pathops.LineCap.BUTT_CAP), s)


# ---------------------------------------------------------------------------
# EXTRA CODING / TYPOGRAPHY / MATH UNICODE SYMBOLS
# ---------------------------------------------------------------------------

def build_multiply(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    d = 160.0
    t = s.sh * 0.98
    return _finish(G.union_all([
        G.diag_bar(mx - d, OP_Y - d, mx + d, OP_Y + d, t, "perp"),
        G.diag_bar(mx - d, OP_Y + d, mx + d, OP_Y - d, t, "perp"),
    ]), s)


def build_divide(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    arm = 205.0
    t = s.sh * 0.98
    d = s.sv * 1.38
    return _finish(G.union_all([
        G.bar(mx - arm, mx + arm, OP_Y, t),
        G.dot(mx, OP_Y + 158.0, d),
        G.dot(mx, OP_Y - 158.0, d),
    ]), s)


def build_plusminus(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    arm = 198.0
    t = s.sh * 0.96
    return _finish(G.union_all([
        G.bar(mx - arm, mx + arm, OP_Y + 86.0, t),
        G.stem(mx, OP_Y + 86.0 - 155.0, OP_Y + 86.0 + 155.0, t),
        G.bar(mx - arm, mx + arm, OP_Y - 160.0, t),
    ]), s)


def build_notequal(s: StyleConfig) -> pathops.Path:
    eq = build_equal(s)
    slash = _finish(G.diag_bar(s.mid_x - 135.0, OP_Y - 210.0, s.mid_x + 135.0, OP_Y + 210.0, s.sh * 0.94, "perp"), s)
    return G.union_all([eq, slash])


def build_lessequal(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 14.0, s.right - 14.0
    t = s.sh * 0.96
    cl = G.polyline([(R, OP_Y + 235.0), (L + 22.0, OP_Y + 75.0), (R, OP_Y - 85.0)])
    chev = G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    bar = G.bar(L + 8.0, R, OP_Y - 200.0, t)
    return _finish(G.union_all([chev, bar]), s)


def build_greaterequal(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 14.0, s.right - 14.0
    t = s.sh * 0.96
    cl = G.polyline([(L, OP_Y + 235.0), (R - 22.0, OP_Y + 75.0), (L, OP_Y - 85.0)])
    chev = G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    bar = G.bar(L, R - 8.0, OP_Y - 200.0, t)
    return _finish(G.union_all([chev, bar]), s)


def build_arrow(s: StyleConfig, direction: str) -> pathops.Path:
    """Single-cell Unicode arrows ← → ↑ ↓ ↔."""
    L, R = s.wide_bearing + 10.0, s.advance - (s.wide_bearing + 10.0)
    mx = s.mid_x
    t = s.sh * 0.96
    head = 158.0
    if direction == "right":
        shaft = G.bar(L, R - 34.0, OP_Y, t)
        cl = G.polyline([(R - head, OP_Y + head), (R - 18.0, OP_Y), (R - head, OP_Y - head)])
        tip = G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
        return _finish(G.union_all([shaft, tip]), s)
    if direction == "left":
        shaft = G.bar(L + 34.0, R, OP_Y, t)
        cl = G.polyline([(L + head, OP_Y + head), (L + 18.0, OP_Y), (L + head, OP_Y - head)])
        tip = G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
        return _finish(G.union_all([shaft, tip]), s)
    if direction == "up":
        y0, y1 = 20.0, 690.0
        shaft = G.stem(mx, y0, y1 - 34.0, t)
        cl = G.polyline([(mx - head, y1 - head), (mx, y1 - 18.0), (mx + head, y1 - head)])
        tip = G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
        return _finish(G.union_all([shaft, tip]), s)
    if direction == "down":
        y0, y1 = 20.0, 690.0
        shaft = G.stem(mx, y0 + 34.0, y1, t)
        cl = G.polyline([(mx - head, y0 + head), (mx, y0 + 18.0), (mx + head, y0 + head)])
        tip = G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
        return _finish(G.union_all([shaft, tip]), s)
    # both (↔)
    shaft = G.bar(L + 34.0, R - 34.0, OP_Y, t)
    h2 = 132.0
    tip_l = G.stroke_mono(G.polyline([(L + h2, OP_Y + h2), (L + 18.0, OP_Y), (L + h2, OP_Y - h2)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    tip_r = G.stroke_mono(G.polyline([(R - h2, OP_Y + h2), (R - 18.0, OP_Y), (R - h2, OP_Y - h2)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    return _finish(G.union_all([shaft, tip_l, tip_r]), s)


def build_ellipsis(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    d = s.sv * 1.18
    cy = d * 0.5 - 4.0
    sep = 168.0
    return _finish(G.union_all([
        G.dot(mx - sep, cy, d),
        G.dot(mx, cy, d),
        G.dot(mx + sep, cy, d),
    ]), s)


def build_bullet(s: StyleConfig) -> pathops.Path:
    return _finish(G.dot(s.mid_x, OP_Y, s.sv * 2.35), s)


def build_periodcentered(s: StyleConfig) -> pathops.Path:
    return _finish(G.dot(s.mid_x, OP_Y, s.sv * 1.56), s)


def build_degree(s: StyleConfig) -> pathops.Path:
    r = 104.0
    cy = s.cap_height - r - 8.0
    return _finish(G.oval_ring(s.mid_x - r, cy - r, s.mid_x + r, cy + r, s.hair * 1.05, s.hair * 1.05, rx=r * 0.92, ry=r * 0.92), s)


def build_check(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 10.0, s.advance - (s.wide_bearing + 10.0)
    cl = G.polyline([(L + 15.0, 290.0), (s.mid_x - 45.0, 88.0), (R - 10.0, 645.0)])
    return _finish(G.stroke_mono(cl, s.sv * 0.98, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=5.0), s)


def build_cross_mark(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    d = 195.0
    t = s.sv * 0.98
    return _finish(G.union_all([
        G.diag_bar(mx - d, OP_Y - d, mx + d, OP_Y + d, t, "perp"),
        G.diag_bar(mx - d, OP_Y + d, mx + d, OP_Y - d, t, "perp"),
    ]), s)


# ---------------------------------------------------------------------------
# DIACRITICS & COMMON LATIN-1 ACCENTED CHARACTERS
# ---------------------------------------------------------------------------

def _accent_acute(s: StyleConfig, y_base: float) -> pathops.Path:
    mx = s.mid_x
    return _finish(G.diag_bar(mx - 65.0, y_base, mx + 82.0, y_base + 145.0, s.sv * 0.82, "horizontal"), s)


def _accent_grave(s: StyleConfig, y_base: float) -> pathops.Path:
    mx = s.mid_x
    return _finish(G.diag_bar(mx - 82.0, y_base + 145.0, mx + 65.0, y_base, s.sv * 0.82, "horizontal"), s)


def _accent_circumflex(s: StyleConfig, y_base: float) -> pathops.Path:
    mx = s.mid_x
    cl = G.polyline([(mx - 125.0, y_base + 12.0), (mx, y_base + 132.0), (mx + 125.0, y_base + 12.0)])
    return _finish(G.stroke_mono(cl, s.sh * 0.86, join=pathops.LineJoin.MITER_JOIN, miter_limit=5.0), s)


def _accent_dieresis(s: StyleConfig, y_base: float) -> pathops.Path:
    mx = s.mid_x
    d = s.sv * 1.24
    sep = 92.0
    cy = y_base + d * 0.5 + 16.0
    return _finish(G.union_all([G.dot(mx - sep, cy, d), G.dot(mx + sep, cy, d)]), s)


def _accent_tilde(s: StyleConfig, y_base: float) -> pathops.Path:
    mx = s.mid_x
    cy = y_base + 72.0
    cl = G.cubic_chain(
        (mx - 145.0, cy - 22.0),
        [
            ((mx - 95.0, cy + 58.0), (mx - 32.0, cy + 58.0), (mx, cy)),
            ((mx + 32.0, cy - 58.0), (mx + 95.0, cy - 58.0), (mx + 145.0, cy + 22.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, s.sv * 0.78, s.sh * 0.84, cap=pathops.LineCap.BUTT_CAP), s)


def _accent_ring(s: StyleConfig, y_base: float) -> pathops.Path:
    mx = s.mid_x
    r = 76.0
    cy = y_base + r + 14.0
    return _finish(G.oval_ring(mx - r, cy - r, mx + r, cy + r, s.hair * 0.95, s.hair * 0.95, rx=r * 0.9, ry=r * 0.9), s)


def _dotless_i(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.42
    top_flag = G.rect(stem_l - 122.0, xh - sh, stem_l + sv, xh)
    vstem = G.rect(stem_l, 0.0, stem_l + sv, xh)
    bot_serif = G.rect(stem_l - 122.0, 0.0, stem_l + sv + 122.0, sh)
    return _finish(G.union_all([vstem, top_flag, bot_serif]), s)


def build_all_punct(s: StyleConfig, latin_glyphs: dict[str, pathops.Path]) -> dict[str, pathops.Path]:
    glyphs: dict[str, pathops.Path] = {
        ".notdef": build_notdef(s),
        "space": G.new_path(),
        "exclam": build_exclam(s),
        "quotedbl": build_quotedbl(s),
        "numbersign": build_numbersign(s),
        "dollar": build_dollar(s),
        "percent": build_percent(s),
        "ampersand": build_ampersand(s),
        "quotesingle": build_quotesingle(s),
        "parenleft": build_parenleft(s),
        "parenright": build_parenright(s),
        "asterisk": build_asterisk(s),
        "plus": build_plus(s),
        "comma": build_comma(s),
        "hyphen": build_hyphen(s),
        "period": build_period(s),
        "slash": build_slash(s),
        "colon": build_colon(s),
        "semicolon": build_semicolon(s),
        "less": build_less(s),
        "equal": build_equal(s),
        "greater": build_greater(s),
        "question": build_question(s),
        "at": build_at(s),
        "bracketleft": build_bracketleft(s),
        "backslash": build_backslash(s),
        "bracketright": build_bracketright(s),
        "asciicircum": build_asciicircum(s),
        "underscore": build_underscore(s),
        "grave": build_grave(s),
        "braceleft": build_braceleft(s),
        "bar": build_bar(s),
        "braceright": build_braceright(s),
        "asciitilde": build_asciitilde(s),
        # Typography & math
        "endash": build_endash(s),
        "emdash": build_emdash(s),
        "ellipsis": build_ellipsis(s),
        "bullet": build_bullet(s),
        "periodcentered": build_periodcentered(s),
        "degree": build_degree(s),
        "multiply": build_multiply(s),
        "divide": build_divide(s),
        "plusminus": build_plusminus(s),
        "notequal": build_notequal(s),
        "lessequal": build_lessequal(s),
        "greaterequal": build_greaterequal(s),
        "arrowleft": build_arrow(s, "left"),
        "arrowup": build_arrow(s, "up"),
        "arrowright": build_arrow(s, "right"),
        "arrowdown": build_arrow(s, "down"),
        "arrowboth": build_arrow(s, "both"),
        "quoteleft": _finish(G.translate(G.rotate(build_comma(s), 180.0, s.mid_x, 0.0), 0.0, 625.0), s, allow_italic=False),
        "quoteright": _finish(G.translate(build_comma(s), 0.0, 635.0), s, allow_italic=False),
        "quotedblleft": G.union_all([
            G.translate(G.rotate(build_comma(s), 180.0, s.mid_x, 0.0), -95.0, 625.0),
            G.translate(G.rotate(build_comma(s), 180.0, s.mid_x, 0.0), 95.0, 625.0),
        ]),
        "quotedblright": G.union_all([
            G.translate(build_comma(s), -95.0, 635.0),
            G.translate(build_comma(s), 95.0, 635.0),
        ]),
        "checkmark": build_check(s),
        "ballotx": build_cross_mark(s),
        "dotlessi": _dotless_i(s),
    }

    # Compose common Latin-1 accented letters cleanly
    y_lc = s.x_height + 64.0
    y_uc = s.cap_height + 54.0
    acc_lc = {
        "acute": _accent_acute(s, y_lc),
        "grave": _accent_grave(s, y_lc),
        "circumflex": _accent_circumflex(s, y_lc),
        "dieresis": _accent_dieresis(s, y_lc),
        "tilde": _accent_tilde(s, y_lc),
        "ring": _accent_ring(s, y_lc),
    }
    acc_uc = {
        "acute": _accent_acute(s, y_uc),
        "grave": _accent_grave(s, y_uc),
        "circumflex": _accent_circumflex(s, y_uc),
        "dieresis": _accent_dieresis(s, y_uc),
        "tilde": _accent_tilde(s, y_uc),
        "ring": _accent_ring(s, y_uc),
    }

    diacritic_map = [
        ("Agrave", "A", "grave"), ("Aacute", "A", "acute"), ("Acircumflex", "A", "circumflex"),
        ("Atilde", "A", "tilde"), ("Adieresis", "A", "dieresis"), ("Aring", "A", "ring"),
        ("Egrave", "E", "grave"), ("Eacute", "E", "acute"), ("Ecircumflex", "E", "circumflex"), ("Edieresis", "E", "dieresis"),
        ("Igrave", "I", "grave"), ("Iacute", "I", "acute"), ("Icircumflex", "I", "circumflex"), ("Idieresis", "I", "dieresis"),
        ("Ntilde", "N", "tilde"),
        ("Ograve", "O", "grave"), ("Oacute", "O", "acute"), ("Ocircumflex", "O", "circumflex"),
        ("Otilde", "O", "tilde"), ("Odieresis", "O", "dieresis"),
        ("Ugrave", "U", "grave"), ("Uacute", "U", "acute"), ("Ucircumflex", "U", "circumflex"), ("Udieresis", "U", "dieresis"),
        ("Yacute", "Y", "acute"),
        ("agrave", "a", "grave"), ("aacute", "a", "acute"), ("acircumflex", "a", "circumflex"),
        ("atilde", "a", "tilde"), ("adieresis", "a", "dieresis"), ("aring", "a", "ring"),
        ("egrave", "e", "grave"), ("eacute", "e", "acute"), ("ecircumflex", "e", "circumflex"), ("edieresis", "e", "dieresis"),
        ("igrave", "dotlessi", "grave"), ("iacute", "dotlessi", "acute"), ("icircumflex", "dotlessi", "circumflex"), ("idieresis", "dotlessi", "dieresis"),
        ("ntilde", "n", "tilde"),
        ("ograve", "o", "grave"), ("oacute", "o", "acute"), ("ocircumflex", "o", "circumflex"),
        ("otilde", "o", "tilde"), ("odieresis", "o", "dieresis"),
        ("ugrave", "u", "grave"), ("uacute", "u", "acute"), ("ucircumflex", "u", "circumflex"), ("udieresis", "u", "dieresis"),
        ("yacute", "y", "acute"), ("ydieresis", "y", "dieresis"),
    ]
    for name, base_name, acc_name in diacritic_map:
        base_p = glyphs[base_name] if base_name in glyphs else latin_glyphs[base_name]
        acc_p = acc_uc[acc_name] if base_name.isupper() else acc_lc[acc_name]
        glyphs[name] = G.union_all([base_p, acc_p])

    return glyphs
