"""Core Latin glyphs (A-Z, a-z, 0-9) for Kestrel Mono.

Designed with JetBrains Mono-inspired proportions (550 x-height, 730 cap height,
600u monospace cell, taut superellipse bowls) paired with Kestrel's subtle
humanist warmth, unmistakable 1/l/I/0 distinction, and true 9-degree italics
(single-story italic 'a', descender-tailed italic 'f', and warm exit hooks).
"""

from __future__ import annotations
import math
import pathops
from .metrics import StyleConfig
from . import geom as G


def _finish(p: pathops.Path, s: StyleConfig, allow_italic: bool = True) -> pathops.Path:
    p = pathops.simplify(p, fix_winding=True)
    if allow_italic and s.is_italic:
        p = G.shear_italic(p, s.slant, pivot_y=s.x_height * 0.5)
    return p


def _italic_exit_foot(x_stem_left: float, sv: float, sh: float, ov: float, k: float) -> pathops.Path:
    """Subtle warm rightward curve at the bottom of an italic vertical stem."""
    x0 = x_stem_left
    cx_end = x0 + sv + 44.0
    cl = G.cubic_chain(
        (x0 + sv * 0.5, 155.0),
        [
            ((x0 + sv * 0.5, 36.0), (x0 + sv * 0.5 + 18.0, sh * 0.48 - ov * 0.4), (cx_end, sh * 0.54)),
        ],
    )
    return G.stroke_aniso(cl, sv, sh * 0.92, cap=pathops.LineCap.BUTT_CAP)


# ---------------------------------------------------------------------------
# UPPERCASE A - Z
# ---------------------------------------------------------------------------

def build_A(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    apex_half = sv * 0.42
    left_leg = G.diag_bar(L + sd * 0.55, 0.0, mx - apex_half + sd * 0.30, cap, sd, "horizontal")
    right_leg = G.diag_bar(R - sd * 0.55, 0.0, mx + apex_half - sd * 0.30, cap, sd, "horizontal")
    top_cap = G.rect(mx - apex_half, cap - sh, mx + apex_half, cap)
    # Crossbar positioned below geometric center for generous top counter
    bar_y = cap * 0.30
    cross = G.bar(L + 85.0, R - 85.0, bar_y, sh * 0.96)
    return _finish(G.union_all([left_leg, right_leg, top_cap, cross]), s)


def build_B(s: StyleConfig) -> pathops.Path:
    L = s.left + 8.0
    R_bot = s.right - 2.0
    R_top = R_bot - 22.0
    cap = s.cap_height
    mid = cap * 0.53
    sv, sh, thin = s.sv, s.sh, s.thin
    k = s.super_k

    # Left vertical stem
    vstem = G.rect(L, 0.0, L + sv, cap)

    # Upper bowl
    top_r = min((cap - (mid - thin * 0.5)) * 0.47, 150.0)
    top_outer = G.squircle(L, mid - thin * 0.5, R_top, cap, rx=top_r, ry=top_r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    top_inner = G.squircle(
        L + sv, mid + thin * 0.5, R_top - sv, cap - sh,
        rx=max(top_r - sv * 0.95, 18.0), ry=max(top_r - sh * 0.95, 18.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    upper = G.diff(top_outer, top_inner)

    # Lower bowl (slightly wider and taller for visual stability)
    bot_r = min((mid + thin * 0.5) * 0.47, 165.0)
    bot_outer = G.squircle(L, 0.0, R_bot, mid + thin * 0.5, rx=bot_r, ry=bot_r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    bot_inner = G.squircle(
        L + sv, sh, R_bot - sv, mid - thin * 0.5,
        rx=max(bot_r - sv * 0.95, 18.0), ry=max(bot_r - sh * 0.95, 18.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    lower = G.diff(bot_outer, bot_inner)

    return _finish(G.union_all([vstem, upper, lower]), s)


def build_C(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=195.0, ry=205.0, k=s.super_k)
    # Clean open right aperture
    cut = G.rect(s.mid_x + 25.0, cap * 0.255, R + 40.0, cap * 0.745)
    return _finish(G.diff(ring, cut), s)


def build_D(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 215.0, 235.0
    outer = G.squircle(L, 0.0, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(
        L + sv, sh, R - sv, cap - sh,
        rx=max(rx - sv * 0.95, 24.0), ry=max(ry - sh * 0.95, 24.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    return _finish(G.diff(outer, inner), s)


def build_E(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 10.0, s.advance - (s.narrow_bearing - 16.0)
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    return _finish(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(L, cap - sh, R, cap),
        G.bar(L, R - 34.0, cap * 0.525, sh * 0.95),
        G.rect(L, 0.0, R, sh),
    ]), s)


def build_F(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 8.0, s.advance - (s.narrow_bearing - 18.0)
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    return _finish(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(L, cap - sh, R, cap),
        G.bar(L, R - 40.0, cap * 0.51, sh * 0.95),
    ]), s)


def build_G(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    ring = G.oval_ring(L, -ov, R, cap + ov, sv, sh, rx=195.0, ry=205.0, k=s.super_k)
    # Open upper-right gap
    cut = G.rect(s.mid_x + 25.0, cap * 0.45, R + 40.0, cap * 0.745)
    base = G.diff(ring, cut)
    # Crisp horizontal spur & vertical right anchor down to baseline
    bar_y = cap * 0.46
    spur = G.rect(s.mid_x + 4.0, bar_y - sh, R, bar_y)
    # Ensure bottom right sits firmly on the ring
    anchor = G.rect(R - sv, 0.0, R, bar_y)
    # Keep bottom curve smooth by intersecting anchor above baseline
    return _finish(G.union_all([base, spur, G.rect(R - sv, 90.0, R, bar_y)]), s)


def build_H(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    return _finish(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(R - sv, 0.0, R, cap),
        G.bar(L, R, cap * 0.52, sh * 0.96),
    ]), s)


def build_I(s: StyleConfig) -> pathops.Path:
    """Distinct uppercase I with full horizontal top & bottom serifs."""
    mx = s.mid_x
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    serif_half = 160.0
    return _finish(G.union_all([
        G.stem(mx, 0.0, cap, sv),
        G.rect(mx - serif_half, cap - sh, mx + serif_half, cap),
        G.rect(mx - serif_half, 0.0, mx + serif_half, sh),
    ]), s)


def build_J(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 22.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    # Top serif bar reaching left of stem
    top_serif = G.rect(s.mid_x - 75.0, cap - sh, R + 34.0, cap)
    # Vertical stem + curved bottom hook
    rx, ry = 175.0, 175.0
    outer = G.squircle(L, -ov, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    inner = G.squircle(
        L + sv, sh - ov, R - sv, cap + 40.0,
        rx=max(rx - sv * 0.95, 22.0), ry=max(ry - sh * 0.95, 22.0),
        k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0),
    )
    hook = G.diff(outer, inner)
    # Trim the left vertical above the hook
    cut_left = G.rect(L - 40.0, 210.0, R - sv - 10.0, cap + 60.0)
    body = G.diff(hook, cut_left)
    return _finish(G.union_all([body, top_serif]), s)


def build_K(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right + 4.0
    cap = s.cap_height
    sv, sd = s.sv, s.sd
    vstem = G.rect(L, 0.0, L + sv, cap)
    # Upper diagonal meets vertical stem cleanly around y = 290
    join_x = L + sv * 0.65
    join_y = cap * 0.39
    upper_diag = G.diag_bar(join_x, join_y, R - sd * 0.45, cap, sd, "horizontal")
    # Lower diagonal branches cleanly off upper diagonal (JetBrains / humanist detail!)
    branch_t = 0.27
    bx = join_x + (R - sd * 0.45 - join_x) * branch_t
    by = join_y + (cap - join_y) * branch_t
    lower_diag = G.diag_bar(bx, by, R - sd * 0.42, 0.0, sd * 1.02, "horizontal")
    # Clip any slight left overhang past L
    combined = G.union_all([vstem, upper_diag, lower_diag])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R + 20.0, cap)), s)


def build_L(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 4.0, s.advance - (s.narrow_bearing - 22.0)
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    return _finish(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(L, 0.0, R, sh),
    ]), s)


def build_M(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing, s.advance - s.wide_bearing
    mx = s.mid_x
    cap = s.cap_height
    sv = s.sv * 0.94
    sd = s.sd * 0.90
    apex_y = 140.0
    left_stem = G.rect(L, 0.0, L + sv, cap)
    right_stem = G.rect(R - sv, 0.0, R, cap)
    left_diag = G.diag_bar(L + sv * 0.52, cap, mx - sd * 0.22, apex_y, sd, "horizontal")
    right_diag = G.diag_bar(R - sv * 0.52, cap, mx + sd * 0.22, apex_y, sd, "horizontal")
    apex_fill = G.rect(mx - sd * 0.45, apex_y, mx + sd * 0.45, apex_y + s.sh * 0.85)
    combined = G.union_all([left_stem, right_stem, left_diag, right_diag, apex_fill])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R, cap)), s)


def build_N(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap = s.cap_height
    sv, sd = s.sv, s.sd * 0.96
    left_stem = G.rect(L, 0.0, L + sv, cap)
    right_stem = G.rect(R - sv, 0.0, R, cap)
    diag = G.diag_bar(L + sv * 0.52, cap, R - sv * 0.52, 0.0, sd, "horizontal")
    combined = G.union_all([left_stem, right_stem, diag])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R, cap)), s)


def build_O(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    cap, ov = s.cap_height, s.overshoot
    return _finish(G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=205.0, ry=215.0, k=s.super_k), s)


def build_P(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 10.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl_bot = cap * 0.41
    vstem = G.rect(L, 0.0, L + sv, cap)
    r = min((cap - bowl_bot) * 0.47, 175.0)
    outer = G.squircle(L, bowl_bot, R, cap, rx=r, ry=r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(
        L + sv, bowl_bot + sh, R - sv, cap - sh,
        rx=max(r - sv * 0.95, 18.0), ry=max(r - sh * 0.95, 18.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    return _finish(G.union_all([vstem, G.diff(outer, inner)]), s)


def build_Q(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=205.0, ry=215.0, k=s.super_k)
    # Clean diagonal tail slicing through lower-right bowl
    tail = G.diag_bar(325.0, 175.0, R - 20.0, -95.0, s.sd * 0.95, "horizontal")
    return _finish(G.union_all([ring, tail]), s)


def build_R(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 12.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, sd, k = s.sv, s.sh, s.sd, s.super_k
    bowl_bot = cap * 0.43
    vstem = G.rect(L, 0.0, L + sv, cap)
    r = min((cap - bowl_bot) * 0.47, 170.0)
    outer = G.squircle(L, bowl_bot, R - 8.0, cap, rx=r, ry=r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(
        L + sv, bowl_bot + sh, R - 8.0 - sv, cap - sh,
        rx=max(r - sv * 0.95, 18.0), ry=max(r - sh * 0.95, 18.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    leg = G.diag_bar(L + sv + 145.0, bowl_bot + sh * 0.65, R - sd * 0.42, 0.0, sd, "horizontal")
    return _finish(G.union_all([vstem, G.diff(outer, inner), leg]), s)


def build_S(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    # Build centerline for an optical S (slightly narrower top than bottom)
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = cap * 0.525
    xl_top = L + sv * 0.5 + 14.0
    xr_top = R - sv * 0.5 - 12.0
    xl_bot = L + sv * 0.5
    xr_bot = R - sv * 0.5

    cl = G.cubic_chain(
        (xr_top, cap - 155.0),
        [
            ((xr_top, top_y - 10.0), (mx + 125.0, top_y), (mx - 6.0, top_y)),
            ((mx - 125.0, top_y), (xl_top, top_y - 18.0), (xl_top, mid_y + 150.0)),
            ((xl_top, mid_y + 38.0), (xl_top + 48.0, mid_y + 18.0), (mx + 6.0, mid_y)),
            ((xr_bot - 45.0, mid_y - 20.0), (xr_bot, mid_y - 45.0), (xr_bot, bot_y + 155.0)),
            ((xr_bot, bot_y + 16.0), (mx + 135.0, bot_y), (mx + 4.0, bot_y)),
            ((mx - 135.0, bot_y), (xl_bot, bot_y + 14.0), (xl_bot, 175.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv * 0.97, sh * 0.98, cap=pathops.LineCap.BUTT_CAP), s)


def build_T(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    cap = s.cap_height
    return _finish(G.union_all([
        G.rect(L, cap - s.sh, R, cap),
        G.stem(s.mid_x, 0.0, cap, s.sv),
    ]), s)


def build_U(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 195.0, 200.0
    outer = G.squircle(L, -ov, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    inner = G.squircle(
        L + sv, sh - ov, R - sv, cap + 40.0,
        rx=max(rx - sv * 0.95, 22.0), ry=max(ry - sh * 0.95, 22.0),
        k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0),
    )
    return _finish(G.diff(outer, inner), s)


def build_V(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    mx = s.mid_x
    cap = s.cap_height
    sd, sv = s.sd, s.sv
    apex_half = sv * 0.42
    left_leg = G.diag_bar(L + sd * 0.55, cap, mx - apex_half + sd * 0.30, 0.0, sd, "horizontal")
    right_leg = G.diag_bar(R - sd * 0.55, cap, mx + apex_half - sd * 0.30, 0.0, sd, "horizontal")
    bot_cap = G.rect(mx - apex_half, 0.0, mx + apex_half, s.sh)
    return _finish(G.union_all([left_leg, right_leg, bot_cap]), s)


def build_W(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 10.0, s.advance - (s.wide_bearing - 10.0)
    mx = s.mid_x
    cap = s.cap_height
    sd = s.sd * 0.88
    mid_top = cap * 0.78  # Raised inner peak (JetBrains/humanist clarity)
    lx = L + (mx - L) * 0.48
    rx = R - (R - mx) * 0.48
    s1 = G.diag_bar(L + sd * 0.52, cap, lx, 0.0, sd, "horizontal")
    s2 = G.diag_bar(lx + sd * 0.14, 0.0, mx - sd * 0.14, mid_top, sd * 0.94, "horizontal")
    s3 = G.diag_bar(mx + sd * 0.14, mid_top, rx - sd * 0.14, 0.0, sd * 0.94, "horizontal")
    s4 = G.diag_bar(rx, 0.0, R - sd * 0.52, cap, sd, "horizontal")
    combined = G.union_all([s1, s2, s3, s4])
    return _finish(G.intersect(combined, G.rect(L - 10.0, 0.0, R + 10.0, cap)), s)


def build_X(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 4.0, s.right + 4.0
    cap = s.cap_height
    sd = s.sd * 0.97
    d1 = G.diag_bar(L + sd * 0.55, 0.0, R - sd * 0.55, cap, sd, "horizontal")
    d2 = G.diag_bar(L + sd * 0.55, cap, R - sd * 0.55, 0.0, sd, "horizontal")
    return _finish(G.union_all([d1, d2]), s)


def build_Y(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 4.0, s.advance - (s.wide_bearing + 4.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sd = s.sv, s.sd
    fork_y = cap * 0.44
    d1 = G.diag_bar(L + sd * 0.55, cap, mx - sv * 0.15, fork_y, sd, "horizontal")
    d2 = G.diag_bar(R - sd * 0.55, cap, mx + sv * 0.15, fork_y, sd, "horizontal")
    vstem = G.stem(mx, 0.0, fork_y + s.sh * 0.6, sv)
    return _finish(G.union_all([d1, d2, vstem]), s)


def build_Z(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 16.0, s.advance - (s.narrow_bearing - 16.0)
    cap = s.cap_height
    sh, sd = s.sh, s.sd
    top = G.rect(L, cap - sh, R, cap)
    bot = G.rect(L, 0.0, R, sh)
    diag = G.diag_bar(R - sd * 0.58, cap - sh * 0.35, L + sd * 0.58, sh * 0.35, sd, "horizontal")
    combined = G.union_all([top, bot, diag])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R, cap)), s)


# ---------------------------------------------------------------------------
# LOWERCASE a - z  (x-height = 550, ascender = 755, descender = -225)
# ---------------------------------------------------------------------------

def build_a(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k

    if s.is_italic:
        # True single-story italic 'a' with warm exit foot
        bowl = G.oval_ring(L, -ov, R, xh + ov, sv, sh, rx=165.0, ry=165.0, k=k)
        vstem = G.rect(R - sv, 120.0, R, xh)
        foot = _italic_exit_foot(R - sv, sv, sh, ov, k)
        return _finish(G.union_all([bowl, vstem, foot]), s)

    # Roman double-story 'a' (JetBrains Mono clarity + humanist lower counter)
    # Upper arch from open left terminal flowing into right stem
    arch_outer = G.squircle(
        L + 16.0, 0.0, R, xh + ov,
        rx=165.0, ry=158.0, k=k,
        r_bl=(0, 0), r_br=(0, 0),
    )
    arch_inner = G.squircle(
        L + 16.0 + sv, -40.0, R - sv, xh + ov - sh,
        rx=max(165.0 - sv * 0.95, 16.0), ry=max(158.0 - sh * 0.95, 16.0),
        k=k * 0.94, r_bl=(0, 0), r_br=(0, 0),
    )
    arch = G.diff(arch_outer, arch_inner)
    # Trim left side of upper arch below y = 390 to create crisp open top terminal
    arch = G.diff(arch, G.rect(L - 40.0, -50.0, L + 16.0 + sv + 20.0, xh - 155.0))

    # Lower teardrop/squircle bowl
    bowl_top = 315.0
    brx, bry = 148.0, 138.0
    b_outer = G.squircle(
        L, -ov, R, bowl_top,
        rx=brx, ry=bry, k=k,
        r_tr=(0, 0), r_br=(0, 0),
    )
    b_inner = G.squircle(
        L + sv, sh - ov, R - sv, bowl_top - thin,
        rx=max(brx - sv * 0.95, 16.0), ry=max(bry - thin * 0.95, 16.0),
        k=k * 0.94, r_tr=(0, 0), r_br=(0, 0),
    )
    bowl = G.diff(b_outer, b_inner)
    return _finish(G.union_all([arch, bowl]), s)


def build_b(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 2.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, asc)
    rx, ry = 178.0, 175.0
    outer = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(
        L + sv, sh - ov, R - sv, xh + ov - sh,
        rx=max(rx - sv * 0.95, 20.0), ry=max(ry - sh * 0.95, 20.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    return _finish(G.union_all([vstem, G.diff(outer, inner)]), s)


def build_c(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    xh, ov = s.x_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, xh + ov, s.sv, s.sh, rx=178.0, ry=178.0, k=s.super_k)
    cut = G.rect(s.mid_x + 28.0, xh * 0.27, R + 40.0, xh * 0.73)
    return _finish(G.diff(ring, cut), s)


def build_d(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 4.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(R - sv, 0.0, R, asc)
    rx, ry = 178.0, 175.0
    outer = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    inner = G.squircle(
        L + sv, sh - ov, R - sv, xh + ov - sh,
        rx=max(rx - sv * 0.95, 20.0), ry=max(ry - sh * 0.95, 20.0),
        k=k * 0.95, r_tr=(0, 0), r_br=(0, 0),
    )
    if s.is_italic:
        vstem = G.rect(R - sv, 120.0, R, asc)
        foot = _italic_exit_foot(R - sv, sv, sh, ov, k)
        return _finish(G.union_all([vstem, G.diff(outer, inner), foot]), s)
    return _finish(G.union_all([vstem, G.diff(outer, inner)]), s)


def build_e(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, thin = s.sv, s.sh, s.thin
    ring = G.oval_ring(L, -ov, R, xh + ov, sv, sh, rx=178.0, ry=175.0, k=s.super_k)
    bar_y = xh * 0.51
    # Open lower-right aperture below crossbar
    cut = G.rect(s.mid_x + 25.0, xh * 0.25, R + 40.0, bar_y)
    base = G.diff(ring, cut)
    cross = G.rect(L + sv * 0.5, bar_y - thin * 0.5, R, bar_y + thin * 0.5)
    # Clip crossbar cleanly to outer ring boundary
    outer_clip = G.squircle(L, -ov, R, xh + ov, rx=178.0, ry=175.0, k=s.super_k)
    return _finish(G.intersect(G.union_all([base, cross]), outer_clip), s)


def build_f(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k

    stem_x = mx - sv * 0.65
    top_right = s.right - 14.0

    # Smooth curved top arch hooking right
    cl = G.cubic_chain(
        (stem_x + sv * 0.5, 0.0 if not s.is_italic else -40.0),
        [
            ((stem_x + sv * 0.5, asc - 160.0), (stem_x + sv * 0.5, asc - 160.0), (stem_x + sv * 0.5, asc - 160.0)),
        ],
    )
    # Build top hook cleanly with squircle difference
    hook_r = 148.0
    outer = G.squircle(
        stem_x, 0.0, top_right + 12.0, asc + ov,
        rx=hook_r, ry=hook_r, k=k,
        r_bl=(0, 0), r_br=(0, 0), r_tr=(0, 0),
    )
    inner = G.squircle(
        stem_x + sv, -40.0, top_right + 60.0, asc + ov - sh,
        rx=max(hook_r - sv * 0.95, 16.0), ry=max(hook_r - sh * 0.95, 16.0),
        k=k * 0.95, r_bl=(0, 0), r_br=(0, 0), r_tr=(0, 0),
    )
    hook = G.diff(outer, inner)
    # Trim right vertical tail of the squircle box
    hook = G.diff(hook, G.rect(stem_x + sv + 1.0, -50.0, top_right + 80.0, asc + ov - sh - 2.0))
    # Crossbar slightly wider on right
    cross = G.rect(s.left + 26.0, xh - sh, top_right - 18.0, xh)

    if s.is_italic:
        # True italic 'f' with graceful descender tail sweeping left
        tail_left = s.left - 8.0
        t_r = 128.0
        t_outer = G.squircle(
            tail_left, -170.0, stem_x + sv, 120.0,
            rx=t_r, ry=t_r, k=k,
            r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0),
        )
        t_inner = G.squircle(
            tail_left - 40.0, -170.0 + sh, stem_x, 160.0,
            rx=max(t_r - sv * 0.95, 16.0), ry=max(t_r - sh * 0.95, 16.0),
            k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0),
        )
        tail = G.diff(t_outer, t_inner)
        tail = G.diff(tail, G.rect(tail_left - 60.0, -170.0 + sh + 2.0, stem_x - 1.0, 200.0))
        return _finish(G.union_all([hook, cross, tail]), s)

    return _finish(G.union_all([hook, cross]), s)


def build_g(s: StyleConfig) -> pathops.Path:
    """Clean single-story JetBrains-style 'g' with open descender hook."""
    L, R = s.left + 4.0, s.right - 4.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k

    # Upper bowl (grounded firmly on baseline while leaving generous descender room)
    bowl_bot = 4.0
    rx, ry = 174.0, 168.0
    outer = G.squircle(L, bowl_bot - ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    inner = G.squircle(
        L + sv, bowl_bot - ov + sh, R - sv, xh + ov - sh,
        rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0),
        k=k * 0.95, r_tr=(0, 0), r_br=(0, 0),
    )
    bowl = G.diff(outer, inner)

    # Right stem + graceful curved descender hook
    hrx, hry = 178.0, 155.0
    d_outer = G.squircle(L + 8.0, desc - ov, R, xh, rx=hrx, ry=hry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    d_inner = G.squircle(
        L + 8.0 + sv, desc - ov + sh, R - sv, xh + 40.0,
        rx=max(hrx - sv * 0.95, 18.0), ry=max(hry - sh * 0.95, 18.0),
        k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0),
    )
    hook = G.diff(d_outer, d_inner)
    # Trim left side above descender hook opening
    hook = G.diff(hook, G.rect(L - 40.0, desc + 110.0, R - sv - 1.0, xh + 60.0))
    return _finish(G.union_all([bowl, hook]), s)


def build_h(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, asc)
    arch = G.arch_top_right(L, R, 120.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=165.0, ry=162.0, k=k)
    parts = [vstem, arch]
    if s.is_italic:
        parts.append(_italic_exit_foot(R - sv, sv, sh, ov, k))
    return _finish(G.union_all(parts), s)


def build_i(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.42
    top_flag = G.rect(stem_l - 122.0, xh - sh, stem_l + sv, xh)
    dot_p = G.dot(stem_l + sv * 0.5, 692.0, sv * 1.38)
    if s.is_italic:
        vstem = G.rect(stem_l, 120.0, stem_l + sv, xh)
        foot = _italic_exit_foot(stem_l, sv, sh, ov, k)
        return _finish(G.union_all([vstem, top_flag, foot, dot_p]), s)
    vstem = G.rect(stem_l, 0.0, stem_l + sv, xh)
    bot_serif = G.rect(stem_l - 122.0, 0.0, stem_l + sv + 122.0, sh)
    return _finish(G.union_all([vstem, top_flag, bot_serif, dot_p]), s)


def build_j(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_r = mx + 86.0
    stem_l = stem_r - sv
    top_flag = G.rect(stem_l - 135.0, xh - sh, stem_r, xh)
    dot_p = G.dot(stem_l + sv * 0.5, 692.0, sv * 1.38)

    # Smooth bottom left hook
    hook_l = s.left + 20.0
    hr = 148.0
    outer = G.squircle(hook_l, desc - ov, stem_r, xh, rx=hr, ry=hr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
    inner = G.squircle(
        hook_l - 40.0, desc - ov + sh, stem_l, xh + 40.0,
        rx=max(hr - sv * 0.95, 16.0), ry=max(hr - sh * 0.95, 16.0),
        k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0),
    )
    hook = G.diff(outer, inner)
    hook = G.diff(hook, G.rect(hook_l - 60.0, desc - ov + sh + 2.0, stem_l - 1.0, xh + 60.0))
    return _finish(G.union_all([hook, top_flag, dot_p]), s)


def build_k(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 14.0, s.right - 2.0
    xh, asc = s.x_height, s.ascender
    sv, sd = s.sv, s.sd * 0.96
    vstem = G.rect(L, 0.0, L + sv, asc)
    join_x = L + sv * 0.65
    join_y = xh * 0.40
    upper_d = G.diag_bar(join_x, join_y, R - sd * 0.45, xh, sd, "horizontal")
    t = 0.28
    bx = join_x + (R - sd * 0.45 - join_x) * t
    by = join_y + (xh - join_y) * t
    lower_d = G.diag_bar(bx, by, R - sd * 0.40, 0.0, sd * 1.02, "horizontal")
    combined = G.union_all([vstem, upper_d, lower_d])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R + 20.0, asc)), s)


def build_l(s: StyleConfig) -> pathops.Path:
    """Signature unmistakable coding 'l': tall 755u stem, top-left flag, warm curved right foot."""
    mx = s.mid_x
    asc, ov = s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.80
    top_flag = G.rect(stem_l - 115.0, asc - sh, stem_l + sv, asc)

    # Smooth curved foot sweeping right (impossible to confuse with 1 or I!)
    foot_r = s.right - 26.0
    fr = 135.0
    outer = G.squircle(stem_l, -ov, foot_r, asc, rx=fr, ry=fr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    inner = G.squircle(
        stem_l + sv, sh - ov, foot_r + 50.0, asc + 40.0,
        rx=max(fr - sv * 0.95, 16.0), ry=max(fr - sh * 0.95, 16.0),
        k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0),
    )
    body = G.diff(outer, inner)
    body = G.diff(body, G.rect(stem_l + sv + 1.0, sh - ov + 2.0, foot_r + 60.0, asc + 60.0))
    return _finish(G.union_all([body, top_flag]), s)


def build_m(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 6.0, s.advance - (s.wide_bearing - 6.0)
    xh, ov = s.x_height, s.overshoot
    sv = s.sv * 0.88
    sh = s.sh * 0.92
    k = s.super_k
    mid_stem_l = s.mid_x - sv * 0.5
    vstem = G.rect(L, 0.0, L + sv, xh)
    arch1 = G.arch_top_right(L, mid_stem_l + sv, 0.0, xh + ov, sv, sh, rx=106.0, ry=138.0, k=k, join_drop=40.0)
    arch2 = G.arch_top_right(
        mid_stem_l, R, 115.0 if s.is_italic else 0.0, xh + ov, sv, sh,
        rx=106.0, ry=138.0, k=k, join_drop=40.0,
    )
    parts = [vstem, arch1, arch2]
    if s.is_italic:
        parts.append(_italic_exit_foot(R - sv, sv, sh, ov, k))
    return _finish(G.union_all(parts), s)


def build_n(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, xh)
    arch = G.arch_top_right(L, R, 120.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=165.0, ry=162.0, k=k)
    parts = [vstem, arch]
    if s.is_italic:
        parts.append(_italic_exit_foot(R - sv, sv, sh, ov, k))
    return _finish(G.union_all(parts), s)


def build_o(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    xh, ov = s.x_height, s.overshoot
    return _finish(G.oval_ring(L, -ov, R, xh + ov, s.sv, s.sh, rx=182.0, ry=182.0, k=s.super_k), s)


def build_p(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 2.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, desc, L + sv, xh)
    rx, ry = 178.0, 175.0
    outer = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(
        L + sv, sh - ov, R - sv, xh + ov - sh,
        rx=max(rx - sv * 0.95, 20.0), ry=max(ry - sh * 0.95, 20.0),
        k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0),
    )
    return _finish(G.union_all([vstem, G.diff(outer, inner)]), s)


def build_q(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 4.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(R - sv, desc, R, xh)
    rx, ry = 178.0, 175.0
    outer = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    inner = G.squircle(
        L + sv, sh - ov, R - sv, xh + ov - sh,
        rx=max(rx - sv * 0.95, 20.0), ry=max(ry - sh * 0.95, 20.0),
        k=k * 0.95, r_tr=(0, 0), r_br=(0, 0),
    )
    return _finish(G.union_all([vstem, G.diff(outer, inner)]), s)


def build_r(s: StyleConfig) -> pathops.Path:
    L = s.left + 58.0
    R = s.right - 4.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, xh)
    # Warm curved humanist shoulder arch
    arch = G.arch_top_right(L, R + 35.0, 0.0, xh + ov, sv, sh, rx=165.0, ry=165.0, k=k)
    # Trim the right drop so it ends cleanly as an open shoulder terminal
    arch = G.diff(arch, G.rect(L + sv + 40.0, -40.0, R + 80.0, xh - 115.0))
    arch = G.intersect(arch, G.rect(L, 0.0, R, xh + ov + 20.0))
    return _finish(G.union_all([vstem, arch]), s)


def build_s(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 12.0
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = xh + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = xh * 0.52
    xl_top = L + sv * 0.5 + 12.0
    xr_top = R - sv * 0.5 - 10.0
    xl_bot = L + sv * 0.5
    xr_bot = R - sv * 0.5

    cl = G.cubic_chain(
        (xr_top, xh - 118.0),
        [
            ((xr_top, top_y - 8.0), (mx + 115.0, top_y), (mx - 6.0, top_y)),
            ((mx - 115.0, top_y), (xl_top, top_y - 14.0), (xl_top, mid_y + 110.0)),
            ((xl_top, mid_y + 26.0), (xl_top + 42.0, mid_y + 14.0), (mx + 4.0, mid_y)),
            ((xr_bot - 42.0, mid_y - 16.0), (xr_bot, mid_y - 32.0), (xr_bot, bot_y + 115.0)),
            ((xr_bot, bot_y + 12.0), (mx + 120.0, bot_y), (mx + 4.0, bot_y)),
            ((mx - 120.0, bot_y), (xl_bot, bot_y + 12.0), (xl_bot, 130.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv * 0.96, sh * 0.96, cap=pathops.LineCap.BUTT_CAP), s)


def build_t(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    top_y = 688.0  # Classic typographic t-height slightly below ascender
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.78
    foot_r = s.right - 22.0
    fr = 138.0
    outer = G.squircle(stem_l, -ov, foot_r, top_y, rx=fr, ry=fr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    inner = G.squircle(
        stem_l + sv, sh - ov, foot_r + 50.0, top_y + 40.0,
        rx=max(fr - sv * 0.95, 16.0), ry=max(fr - sh * 0.95, 16.0),
        k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0),
    )
    body = G.diff(outer, inner)
    body = G.diff(body, G.rect(stem_l + sv + 1.0, sh - ov + 2.0, foot_r + 60.0, top_y + 60.0))
    cross = G.rect(s.left + 20.0, xh - sh, foot_r - 12.0, xh)
    return _finish(G.union_all([body, cross]), s)


def build_u(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    # Inverted shoulder arch + right stem
    inv = G.arch_top_right(L, R, 0.0, xh + ov, sv, sh, rx=165.0, ry=162.0, k=k)
    inv = G.mirror_y(inv, xh * 0.5)
    inv = G.mirror_x(inv, s.mid_x)
    if s.is_italic:
        vstem = G.rect(R - sv, 120.0, R, xh)
        foot = _italic_exit_foot(R - sv, sv, sh, ov, k)
        return _finish(G.union_all([inv, vstem, foot]), s)
    vstem = G.rect(R - sv, 0.0, R, xh)
    return _finish(G.union_all([inv, vstem]), s)


def build_v(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 8.0, s.right + 8.0
    mx = s.mid_x
    xh = s.x_height
    sd, sv = s.sd * 0.97, s.sv
    apex_half = sv * 0.42
    d1 = G.diag_bar(L + sd * 0.55, xh, mx - apex_half + sd * 0.30, 0.0, sd, "horizontal")
    d2 = G.diag_bar(R - sd * 0.55, xh, mx + apex_half - sd * 0.30, 0.0, sd, "horizontal")
    bot = G.rect(mx - apex_half, 0.0, mx + apex_half, s.sh * 0.9)
    return _finish(G.union_all([d1, d2, bot]), s)


def build_w(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 10.0, s.advance - (s.wide_bearing - 10.0)
    mx = s.mid_x
    xh = s.x_height
    sd = s.sd * 0.87
    mid_top = xh * 0.82
    lx = L + (mx - L) * 0.48
    rx = R - (R - mx) * 0.48
    s1 = G.diag_bar(L + sd * 0.52, xh, lx, 0.0, sd, "horizontal")
    s2 = G.diag_bar(lx + sd * 0.14, 0.0, mx - sd * 0.14, mid_top, sd * 0.94, "horizontal")
    s3 = G.diag_bar(mx + sd * 0.14, mid_top, rx - sd * 0.14, 0.0, sd * 0.94, "horizontal")
    s4 = G.diag_bar(rx, 0.0, R - sd * 0.52, xh, sd, "horizontal")
    combined = G.union_all([s1, s2, s3, s4])
    return _finish(G.intersect(combined, G.rect(L - 10.0, 0.0, R + 10.0, xh)), s)


def build_x(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    xh = s.x_height
    sd = s.sd * 0.96
    d1 = G.diag_bar(L + sd * 0.55, 0.0, R - sd * 0.55, xh, sd, "horizontal")
    d2 = G.diag_bar(L + sd * 0.55, xh, R - sd * 0.55, 0.0, sd, "horizontal")
    return _finish(G.union_all([d1, d2]), s)


def build_y(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 8.0, s.right + 8.0
    mx = s.mid_x
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sd, sh = s.sd * 0.96, s.sh
    # Left diagonal down to baseline, right diagonal sweeping straight through into a curved descender tail
    d1 = G.diag_bar(L + sd * 0.52, xh, mx - sd * 0.12, 12.0, sd, "horizontal")
    # Smooth right diagonal + curved humanist tail at bottom
    cl = G.cubic_chain(
        (R - sd * 0.52, xh),
        [
            ((mx + 22.0, 65.0), (mx - 12.0, -45.0), (mx - 48.0, -135.0)),
            ((mx - 85.0, desc - ov + sh * 0.5), (mx - 135.0, desc - ov + sh * 0.5), (L + 22.0, desc - ov + sh * 0.5)),
        ],
    )
    right_sweep = G.stroke_aniso(cl, sd * 0.98, sh * 0.95, cap=pathops.LineCap.BUTT_CAP)
    combined = G.union_all([d1, right_sweep])
    return _finish(G.intersect(combined, G.rect(L - 40.0, desc - ov - 20.0, R + 40.0, xh)), s)


def build_z(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh = s.x_height
    sh, sd = s.sh, s.sd * 0.96
    top = G.rect(L, xh - sh, R, xh)
    bot = G.rect(L, 0.0, R, sh)
    diag = G.diag_bar(R - sd * 0.58, xh - sh * 0.35, L + sd * 0.58, sh * 0.35, sd, "horizontal")
    combined = G.union_all([top, bot, diag])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R, xh)), s)


# ---------------------------------------------------------------------------
# DIGITS 0 - 9 (Cap height 730, slashed zero + dotted zero alternate)
# ---------------------------------------------------------------------------

def build_zero(s: StyleConfig, dotted: bool = False) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=196.0, ry=205.0, k=s.super_k)
    if dotted:
        center_dot = G.dot(s.mid_x, cap * 0.50, s.sv * 1.48)
        return _finish(G.union_all([ring, center_dot]), s)
    # Clean diagonal slash contained inside the oval
    slash = G.diag_bar(L + s.sv * 0.72, 118.0, R - s.sv * 0.72, cap - 118.0, s.hair, "perp")
    outer_clip = G.squircle(L, -ov, R, cap + ov, rx=196.0, ry=205.0, k=s.super_k)
    slash = G.intersect(slash, outer_clip)
    return _finish(G.union_all([ring, slash]), s)


def build_one(s: StyleConfig) -> pathops.Path:
    """Unmistakable coding '1': crisp angled flag + centered stem + full base serif."""
    mx = s.mid_x
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    stem_l = mx - sv * 0.35
    vstem = G.rect(stem_l, 0.0, stem_l + sv, cap)
    base = G.rect(s.left + 42.0, 0.0, s.right - 34.0, sh)
    # Angled top-left flag
    flag_x = s.left + 48.0
    flag = G.polygon([
        (stem_l, cap),
        (stem_l + sv * 0.2, cap),
        (stem_l + sv * 0.2, cap - sh * 1.15),
        (flag_x, cap - 170.0),
        (flag_x, cap - 170.0 + sh * 1.08),
    ])
    return _finish(G.union_all([vstem, base, flag]), s)


def build_two(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = cap + ov - sh * 0.5
    xr = R - sv * 0.5
    xl = L + sv * 0.5

    cl = G.cubic_chain(
        (xl + 4.0, cap - 185.0),
        [
            ((xl + 4.0, top_y - 10.0), (mx - 125.0, top_y), (mx, top_y)),
            ((mx + 128.0, top_y), (xr, top_y - 16.0), (xr, cap - 185.0)),
            ((xr, cap - 320.0), (mx + 22.0, 265.0), (L + sv * 0.48, sh * 0.52)),
        ],
    )
    curve = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    base = G.rect(L, 0.0, R, sh)
    combined = G.union_all([curve, base])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R + 20.0, cap + ov + 10.0)), s)


def build_three(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, thin = s.sv, s.sh, s.thin
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = cap * 0.53
    xr_top = R - sv * 0.5 - 16.0
    xr_bot = R - sv * 0.5
    xl = L + sv * 0.5

    cl_top = G.cubic_chain(
        (xl + 16.0, cap - 148.0),
        [
            ((xl + 24.0, top_y - 8.0), (mx - 115.0, top_y), (mx - 6.0, top_y)),
            ((mx + 120.0, top_y), (xr_top, top_y - 16.0), (xr_top, mid_y + 165.0)),
            ((xr_top, mid_y + 18.0), (mx + 115.0, mid_y), (mx - 26.0, mid_y)),
        ],
    )
    cl_bot = G.cubic_chain(
        (mx - 26.0, mid_y),
        [
            ((mx + 130.0, mid_y), (xr_bot, mid_y - 20.0), (xr_bot, bot_y + 175.0)),
            ((xr_bot, bot_y + 16.0), (mx + 130.0, bot_y), (mx - 4.0, bot_y)),
            ((mx - 125.0, bot_y), (xl, bot_y + 16.0), (xl, 160.0)),
        ],
    )
    p1 = G.stroke_aniso(cl_top, sv * 0.96, sh * 0.96, cap=pathops.LineCap.BUTT_CAP)
    p2 = G.stroke_aniso(cl_bot, sv * 0.98, sh * 0.98, cap=pathops.LineCap.BUTT_CAP)
    # Reinforce crisp waist bridge
    waist = G.bar(mx - 28.0, mx + 46.0, mid_y, thin)
    return _finish(G.union_all([p1, p2, waist]), s)


def build_four(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 8.0, s.advance - (s.wide_bearing + 6.0)
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    stem_x = R - 110.0 - sv * 0.5
    bar_y = 215.0
    vstem = G.rect(stem_x, 0.0, stem_x + sv, cap)
    hbar = G.rect(L, bar_y - sh * 0.5, R, bar_y + sh * 0.5)
    diag = G.diag_bar(L + sd * 0.45, bar_y + sh * 0.15, stem_x + sv * 0.35, cap, sd * 0.96, "horizontal")
    combined = G.union_all([vstem, hbar, diag])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R, cap)), s)


def build_five(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    top_bar = G.rect(L + 16.0, cap - sh, R - 16.0, cap)
    upper_stem = G.rect(L + 16.0, 368.0, L + 16.0 + sv * 0.94, cap)

    # Lower rounded belly
    belly_top = 456.0
    bot_y = -ov + sh * 0.5
    xr = R - sv * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (L + 16.0 + sv * 0.45, 378.0),
        [
            ((L + 85.0, belly_top - sh * 0.5), (mx + 120.0, belly_top - sh * 0.5), (xr, belly_top - 138.0)),
            ((xr, bot_y + 18.0), (mx + 135.0, bot_y), (mx, bot_y)),
            ((mx - 125.0, bot_y), (xl, bot_y + 16.0), (xl, 165.0)),
        ],
    )
    belly = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.union_all([top_bar, upper_stem, belly]), s)


def build_six(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k

    # Lower superellipse bowl
    bowl_top = 445.0
    bowl = G.oval_ring(L, -ov, R, bowl_top, sv, sh, rx=185.0, ry=170.0, k=k)
    # Sweeping upper spine curving smoothly into top-right open terminal
    top_y = cap + ov - sh * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (xl, 230.0),
        [
            ((xl, cap - 155.0), (xl + 25.0, top_y - 15.0), (mx + 25.0, top_y)),
            ((mx + 125.0, top_y), (R - sv * 0.5 - 12.0, top_y - 22.0), (R - sv * 0.5 - 12.0, cap - 112.0)),
        ],
    )
    spine = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.union_all([bowl, spine]), s)


def build_seven(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    top = G.rect(L, cap - sh, R, cap)
    # Gently sweeping humanist diagonal from top-right to bottom-left-center
    cl = G.cubic_chain(
        (R - sv * 0.45, cap - sh * 0.45),
        [
            ((R - 75.0, cap * 0.62), (235.0, cap * 0.36), (215.0, 0.0)),
        ],
    )
    leg = G.stroke_aniso(cl, sv * 1.02, sh, cap=pathops.LineCap.BUTT_CAP)
    combined = G.union_all([top, leg])
    return _finish(G.intersect(combined, G.rect(L, 0.0, R, cap)), s)


def build_eight(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k
    mid_y = cap * 0.525
    inset = 22.0
    # Upper bowl (slightly narrower and shorter)
    upper = G.oval_ring(
        L + inset, mid_y - thin * 0.52, R - inset, cap + ov,
        sv * 0.96, sh * 0.94, rx=158.0, ry=142.0, k=k,
    )
    # Lower bowl (full width for grounded stance)
    lower = G.oval_ring(
        L, -ov, R, mid_y + thin * 0.52,
        sv, sh * 0.96, rx=182.0, ry=158.0, k=k,
    )
    return _finish(G.union_all([upper, lower]), s)


def build_nine(s: StyleConfig) -> pathops.Path:
    # Rotated 180° counterpart to '6' (before italic shear so slant tilts forward!)
    L, R = s.left + 6.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl = G.oval_ring(L, -ov, R, 445.0, sv, sh, rx=185.0, ry=170.0, k=k)
    top_y = cap + ov - sh * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (xl, 230.0),
        [
            ((xl, cap - 155.0), (xl + 25.0, top_y - 15.0), (mx + 25.0, top_y)),
            ((mx + 125.0, top_y), (R - sv * 0.5 - 12.0, top_y - 22.0), (R - sv * 0.5 - 12.0, cap - 112.0)),
        ],
    )
    six_upright = G.union_all([bowl, G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)])
    nine_upright = G.rotate(six_upright, 180.0, mx, cap * 0.5)
    return _finish(nine_upright, s)


def build_all_latin(s: StyleConfig) -> dict[str, pathops.Path]:
    """Build all uppercase A-Z, lowercase a-z, digits 0-9, and zero.dotted."""
    glyphs: dict[str, pathops.Path] = {
        "A": build_A(s), "B": build_B(s), "C": build_C(s), "D": build_D(s),
        "E": build_E(s), "F": build_F(s), "G": build_G(s), "H": build_H(s),
        "I": build_I(s), "J": build_J(s), "K": build_K(s), "L": build_L(s),
        "M": build_M(s), "N": build_N(s), "O": build_O(s), "P": build_P(s),
        "Q": build_Q(s), "R": build_R(s), "S": build_S(s), "T": build_T(s),
        "U": build_U(s), "V": build_V(s), "W": build_W(s), "X": build_X(s),
        "Y": build_Y(s), "Z": build_Z(s),
        "a": build_a(s), "b": build_b(s), "c": build_c(s), "d": build_d(s),
        "e": build_e(s), "f": build_f(s), "g": build_g(s), "h": build_h(s),
        "i": build_i(s), "j": build_j(s), "k": build_k(s), "l": build_l(s),
        "m": build_m(s), "n": build_n(s), "o": build_o(s), "p": build_p(s),
        "q": build_q(s), "r": build_r(s), "s": build_s(s), "t": build_t(s),
        "u": build_u(s), "v": build_v(s), "w": build_w(s), "x": build_x(s),
        "y": build_y(s), "z": build_z(s),
        "zero": build_zero(s, dotted=False),
        "zero.dotted": build_zero(s, dotted=True),
        "one": build_one(s),
        "two": build_two(s),
        "three": build_three(s),
        "four": build_four(s),
        "five": build_five(s),
        "six": build_six(s),
        "seven": build_seven(s),
        "eight": build_eight(s),
        "nine": build_nine(s),
    }
    return glyphs
