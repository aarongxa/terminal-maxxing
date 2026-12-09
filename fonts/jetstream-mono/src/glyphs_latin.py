"""Core Latin glyphs (A-Z, a-z, 0-9) for Jetstream Mono.

Faithfully models JetBrains Mono's signature proportions & anatomy:
- Generous 484u letter width inside the 600u monospace cell (tight word knit)
- Tall 550 x-height, 730 cap height, 750 ascender, -230 descender
- Taut stadium-oval superellipses (super_k = 0.63) & flat 0/90-deg terminal cuts
- Pure circular dots (i, j, centered-dot zero default with +zero slashed)
- Iconic curved-foot 'l' & 't', single-story 'g', double-story 'a',
  straight-spined '6'/'9', clean angled '7' (no left hook), deep-V 'M',
  tall-apex 'W'/'w', and true 9-degree italics (single-story 'a', tailed 'f').
"""

from __future__ import annotations
import pathops
from .metrics import StyleConfig
from . import geom as G


def _finish(p: pathops.Path, s: StyleConfig, allow_italic: bool = True) -> pathops.Path:
    p = pathops.simplify(p, fix_winding=True)
    if allow_italic and s.is_italic:
        p = G.shear_italic(p, s.slant, pivot_y=s.x_height * 0.5)
    return p


def _italic_exit_foot(x_stem_left: float, sv: float, sh: float, ov: float) -> pathops.Path:
    """Subtle JetBrains Mono italic baseline exit turn."""
    x0 = x_stem_left
    cx_end = x0 + sv + 40.0
    cl = G.cubic_chain(
        (x0 + sv * 0.5, 148.0),
        [((x0 + sv * 0.5, 34.0), (x0 + sv * 0.5 + 16.0, sh * 0.48 - ov * 0.35), (cx_end, sh * 0.52))],
    )
    return G.stroke_aniso(cl, sv, sh * 0.94, cap=pathops.LineCap.BUTT_CAP)


# ---------------------------------------------------------------------------
# UPPERCASE A - Z (484u fill, cap height 730)
# ---------------------------------------------------------------------------

def build_A(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    apex_half = sv * 0.50
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.55, 0.0, mx - apex_half + sd * 0.28, cap, sd, "horizontal"),
        G.diag_bar(R - sd * 0.55, 0.0, mx + apex_half - sd * 0.28, cap, sd, "horizontal"),
        G.rect(mx - apex_half, cap - sh, mx + apex_half, cap),
        G.bar(L + 84.0, R - 84.0, cap * 0.305, sh * 0.96),
    ]), s)


def build_B(s: StyleConfig) -> pathops.Path:
    L = s.left + 8.0
    R_bot = s.right - 2.0
    R_top = R_bot - 22.0
    cap = s.cap_height
    mid = cap * 0.53
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k

    vstem = G.rect(L, 0.0, L + sv, cap)
    tr = 136.0
    top_o = G.squircle(L, mid - thin * 0.5, R_top, cap, rx=tr, ry=tr, k=k, r_tl=(0, 0), r_bl=(0, 0))
    top_i = G.squircle(L + sv, mid + thin * 0.5, R_top - sv, cap - sh, rx=max(tr - sv * 0.95, 16.0), ry=max(tr - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    br = 150.0
    bot_o = G.squircle(L, 0.0, R_bot, mid + thin * 0.5, rx=br, ry=br, k=k, r_tl=(0, 0), r_bl=(0, 0))
    bot_i = G.squircle(L + sv, sh, R_bot - sv, mid - thin * 0.5, rx=max(br - sv * 0.95, 16.0), ry=max(br - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(top_o, top_i), G.diff(bot_o, bot_i)]), s)


def build_C(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=185.0, ry=190.0, k=s.super_k)
    # JetBrains Mono's signature crisp horizontal aperture cut
    cut = G.rect(s.mid_x + 28.0, cap * 0.255, R + 40.0, cap * 0.745)
    return _finish(G.diff(ring, cut), s)


def build_D(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 200.0, 215.0
    o = G.squircle(L, 0.0, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, sh, R - sv, cap - sh, rx=max(rx - sv * 0.95, 22.0), ry=max(ry - sh * 0.95, 22.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.diff(o, i), s)


def build_E(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 6.0, s.advance - (s.narrow_bearing - 14.0)
    cap = s.cap_height
    return _finish(G.union_all([
        G.rect(L, 0.0, L + s.sv, cap),
        G.rect(L, cap - s.sh, R, cap),
        G.bar(L, R - 32.0, cap * 0.52, s.sh * 0.96),
        G.rect(L, 0.0, R, s.sh),
    ]), s)


def build_F(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 4.0, s.advance - (s.narrow_bearing - 16.0)
    cap = s.cap_height
    return _finish(G.union_all([
        G.rect(L, 0.0, L + s.sv, cap),
        G.rect(L, cap - s.sh, R, cap),
        G.bar(L, R - 38.0, cap * 0.51, s.sh * 0.96),
    ]), s)


def build_G(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    ring = G.oval_ring(L, -ov, R, cap + ov, sv, sh, rx=185.0, ry=190.0, k=s.super_k)
    base = G.diff(ring, G.rect(s.mid_x + 28.0, cap * 0.44, R + 40.0, cap * 0.745))
    bar_y = cap * 0.455
    spur = G.rect(s.mid_x + 4.0, bar_y - sh, R, bar_y)
    return _finish(G.union_all([base, spur, G.rect(R - sv, 85.0, R, bar_y)]), s)


def build_H(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap = s.cap_height
    return _finish(G.union_all([
        G.rect(L, 0.0, L + s.sv, cap),
        G.rect(R - s.sv, 0.0, R, cap),
        G.bar(L, R, cap * 0.52, s.sh * 0.96),
    ]), s)


def build_I(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    cap = s.cap_height
    serif_half = 172.0
    return _finish(G.union_all([
        G.stem(mx, 0.0, cap, s.sv),
        G.rect(mx - serif_half, cap - s.sh, mx + serif_half, cap),
        G.rect(mx - serif_half, 0.0, mx + serif_half, s.sh),
    ]), s)


def build_J(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 18.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    top_serif = G.rect(s.mid_x - 86.0, cap - sh, R + 28.0, cap)
    rx, ry = 172.0, 175.0
    o = G.squircle(L, -ov, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, cap + 40.0, rx=max(rx - sv * 0.95, 20.0), ry=max(ry - sh * 0.95, 20.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0))
    body = G.diff(G.diff(o, i), G.rect(L - 40.0, 210.0, R - sv - 10.0, cap + 60.0))
    return _finish(G.union_all([body, top_serif]), s)


def build_K(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right + 4.0
    cap = s.cap_height
    sv, sd = s.sv, s.sd
    vstem = G.rect(L, 0.0, L + sv, cap)
    jx, jy = L + sv * 0.65, cap * 0.39
    up = G.diag_bar(jx, jy, R - sd * 0.45, cap, sd, "horizontal")
    t = 0.27
    bx = jx + (R - sd * 0.45 - jx) * t
    by = jy + (cap - jy) * t
    dn = G.diag_bar(bx, by, R - sd * 0.42, 0.0, sd * 1.02, "horizontal")
    return _finish(G.intersect(G.union_all([vstem, up, dn]), G.rect(L, 0.0, R + 20.0, cap)), s)


def build_L(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 2.0, s.advance - (s.narrow_bearing - 22.0)
    cap = s.cap_height
    return _finish(G.union_all([G.rect(L, 0.0, L + s.sv, cap), G.rect(L, 0.0, R, s.sh)]), s)


def build_M(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono signature deep central V reaching down to y = 112."""
    L, R = s.wide_bearing, s.advance - s.wide_bearing
    mx = s.mid_x
    cap = s.cap_height
    sv = s.sv * 0.94
    sd = s.sd * 0.90
    apex_y = 112.0
    return _finish(G.intersect(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(R - sv, 0.0, R, cap),
        G.diag_bar(L + sv * 0.52, cap, mx - sd * 0.22, apex_y, sd, "horizontal"),
        G.diag_bar(R - sv * 0.52, cap, mx + sd * 0.22, apex_y, sd, "horizontal"),
        G.rect(mx - sd * 0.44, apex_y, mx + sd * 0.44, apex_y + s.sh * 0.85),
    ]), G.rect(L, 0.0, R, cap)), s)


def build_N(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap = s.cap_height
    sv, sd = s.sv, s.sd * 0.96
    return _finish(G.intersect(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(R - sv, 0.0, R, cap),
        G.diag_bar(L + sv * 0.52, cap, R - sv * 0.52, 0.0, sd, "horizontal"),
    ]), G.rect(L, 0.0, R, cap)), s)


def build_O(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    cap, ov = s.cap_height, s.overshoot
    return _finish(G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=192.0, ry=198.0, k=s.super_k), s)


def build_P(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 10.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl_bot = cap * 0.40
    vstem = G.rect(L, 0.0, L + sv, cap)
    r = 160.0
    o = G.squircle(L, bowl_bot, R, cap, rx=r, ry=r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, bowl_bot + sh, R - sv, cap - sh, rx=max(r - sv * 0.95, 18.0), ry=max(r - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_Q(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=192.0, ry=198.0, k=s.super_k)
    # JetBrains Mono's signature compact crisp diagonal Q tail
    tail = G.diag_bar(336.0, 168.0, R - 16.0, -90.0, s.sd * 0.94, "horizontal")
    return _finish(G.union_all([ring, tail]), s)


def build_R(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 12.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, sd, k = s.sv, s.sh, s.sd, s.super_k
    bowl_bot = cap * 0.42
    vstem = G.rect(L, 0.0, L + sv, cap)
    r = 156.0
    o = G.squircle(L, bowl_bot, R - 6.0, cap, rx=r, ry=r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, bowl_bot + sh, R - 6.0 - sv, cap - sh, rx=max(r - sv * 0.95, 18.0), ry=max(r - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    leg = G.diag_bar(L + sv + 148.0, bowl_bot + sh * 0.65, R - sd * 0.42, 0.0, sd, "horizontal")
    return _finish(G.union_all([vstem, G.diff(o, i), leg]), s)


def build_S(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = cap * 0.525
    xl_t, xr_t = L + sv * 0.5 + 12.0, R - sv * 0.5 - 10.0
    xl_b, xr_b = L + sv * 0.5, R - sv * 0.5
    cl = G.cubic_chain(
        (xr_t, cap - 150.0),
        [
            ((xr_t, top_y - 6.0), (mx + 138.0, top_y), (mx - 6.0, top_y)),
            ((mx - 138.0, top_y), (xl_t, top_y - 10.0), (xl_t, mid_y + 150.0)),
            ((xl_t, mid_y + 32.0), (xl_t + 44.0, mid_y + 14.0), (mx + 6.0, mid_y)),
            ((xr_b - 44.0, mid_y - 16.0), (xr_b, mid_y - 36.0), (xr_b, bot_y + 152.0)),
            ((xr_b, bot_y + 10.0), (mx + 146.0, bot_y), (mx + 4.0, bot_y)),
            ((mx - 146.0, bot_y), (xl_b, bot_y + 10.0), (xl_b, 172.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv * 0.98, sh * 0.98, cap=pathops.LineCap.BUTT_CAP), s)


def build_T(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 4.0, s.advance - (s.wide_bearing + 4.0)
    cap = s.cap_height
    return _finish(G.union_all([G.rect(L, cap - s.sh, R, cap), G.stem(s.mid_x, 0.0, cap, s.sv)]), s)


def build_U(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 188.0, 192.0
    o = G.squircle(L, -ov, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, cap + 40.0, rx=max(rx - sv * 0.95, 20.0), ry=max(ry - sh * 0.95, 20.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0))
    return _finish(G.diff(o, i), s)


def build_V(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 4.0, s.advance - (s.wide_bearing + 4.0)
    mx = s.mid_x
    cap = s.cap_height
    sd, sv = s.sd, s.sv
    apex_half = sv * 0.48
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.55, cap, mx - apex_half + sd * 0.28, 0.0, sd, "horizontal"),
        G.diag_bar(R - sd * 0.55, cap, mx + apex_half - sd * 0.28, 0.0, sd, "horizontal"),
        G.rect(mx - apex_half, 0.0, mx + apex_half, s.sh),
    ]), s)


def build_W(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 10.0, s.advance - (s.wide_bearing - 10.0)
    mx = s.mid_x
    cap = s.cap_height
    sd = s.sd * 0.88
    mid_top = cap * 0.83  # Tall JetBrains Mono central apex
    lx = L + (mx - L) * 0.48
    rx = R - (R - mx) * 0.48
    return _finish(G.intersect(G.union_all([
        G.diag_bar(L + sd * 0.52, cap, lx, 0.0, sd, "horizontal"),
        G.diag_bar(lx + sd * 0.14, 0.0, mx - sd * 0.14, mid_top, sd * 0.94, "horizontal"),
        G.diag_bar(mx + sd * 0.14, mid_top, rx - sd * 0.14, 0.0, sd * 0.94, "horizontal"),
        G.diag_bar(rx, 0.0, R - sd * 0.52, cap, sd, "horizontal"),
    ]), G.rect(L - 10.0, 0.0, R + 10.0, cap)), s)


def build_X(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 4.0, s.right + 4.0
    cap = s.cap_height
    sd = s.sd * 0.97
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.55, 0.0, R - sd * 0.55, cap, sd, "horizontal"),
        G.diag_bar(L + sd * 0.55, cap, R - sd * 0.55, 0.0, sd, "horizontal"),
    ]), s)


def build_Y(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 4.0, s.advance - (s.wide_bearing + 4.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sd = s.sv, s.sd
    fork_y = cap * 0.43
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.55, cap, mx - sv * 0.15, fork_y, sd, "horizontal"),
        G.diag_bar(R - sd * 0.55, cap, mx + sv * 0.15, fork_y, sd, "horizontal"),
        G.stem(mx, 0.0, fork_y + s.sh * 0.6, sv),
    ]), s)


def build_Z(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 14.0, s.advance - (s.narrow_bearing - 14.0)
    cap = s.cap_height
    sh, sd = s.sh, s.sd
    return _finish(G.intersect(G.union_all([
        G.rect(L, cap - sh, R, cap),
        G.rect(L, 0.0, R, sh),
        G.diag_bar(R - sd * 0.58, cap - sh * 0.35, L + sd * 0.58, sh * 0.35, sd, "horizontal"),
    ]), G.rect(L, 0.0, R, cap)), s)


# ---------------------------------------------------------------------------
# LOWERCASE a - z (JetBrains Mono exact 550 x-height, 750 ascender, -230 desc)
# ---------------------------------------------------------------------------

def build_a(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k

    if s.is_italic:
        bowl = G.oval_ring(L, -ov, R, xh + ov, sv, sh, rx=164.0, ry=162.0, k=k)
        vstem = G.rect(R - sv, 108.0, R, xh)
        foot = _italic_exit_foot(R - sv, sv, sh, ov)
        return _finish(G.union_all([bowl, vstem, foot]), s)

    # JetBrains Mono's signature double-story 'a' (taut stadium arch + clean lower bowl)
    arch_o = G.squircle(L + 16.0, 0.0, R, xh + ov, rx=160.0, ry=152.0, k=k, r_bl=(0, 0), r_br=(0, 0))
    arch_i = G.squircle(L + 16.0 + sv, -40.0, R - sv, xh + ov - sh, rx=max(160.0 - sv * 0.95, 16.0), ry=max(152.0 - sh * 0.95, 16.0), k=k * 0.94, r_bl=(0, 0), r_br=(0, 0))
    arch = G.diff(G.diff(arch_o, arch_i), G.rect(L - 40.0, -50.0, L + 16.0 + sv + 20.0, xh - 150.0))

    bowl_top = 318.0
    brx, bry = 148.0, 136.0
    b_o = G.squircle(L, -ov, R, bowl_top, rx=brx, ry=bry, k=k, r_tr=(0, 0), r_br=(0, 0))
    b_i = G.squircle(L + sv, sh - ov, R - sv, bowl_top - thin, rx=max(brx - sv * 0.95, 16.0), ry=max(bry - thin * 0.95, 16.0), k=k * 0.94, r_tr=(0, 0), r_br=(0, 0))
    return _finish(G.union_all([arch, G.diff(b_o, b_i)]), s)


def build_b(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 2.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, asc)
    rx, ry = 176.0, 170.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_c(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    xh, ov = s.x_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, xh + ov, s.sv, s.sh, rx=176.0, ry=170.0, k=s.super_k)
    cut = G.rect(s.mid_x + 30.0, xh * 0.27, R + 40.0, xh * 0.73)
    return _finish(G.diff(ring, cut), s)


def build_d(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 4.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 176.0, 170.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tr=(0, 0), r_br=(0, 0))
    if s.is_italic:
        return _finish(G.union_all([G.rect(R - sv, 108.0, R, asc), G.diff(o, i), _italic_exit_foot(R - sv, sv, sh, ov)]), s)
    return _finish(G.union_all([G.rect(R - sv, 0.0, R, asc), G.diff(o, i)]), s)


def build_e(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, thin = s.sv, s.sh, s.thin
    ring = G.oval_ring(L, -ov, R, xh + ov, sv, sh, rx=176.0, ry=170.0, k=s.super_k)
    bar_y = xh * 0.515
    base = G.diff(ring, G.rect(s.mid_x + 28.0, xh * 0.255, R + 40.0, bar_y))
    cross = G.rect(L + sv * 0.5, bar_y - thin * 0.5, R, bar_y + thin * 0.5)
    outer_clip = G.squircle(L, -ov, R, xh + ov, rx=176.0, ry=170.0, k=s.super_k)
    return _finish(G.intersect(G.union_all([base, cross]), outer_clip), s)


def build_f(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_x = mx - sv * 0.65
    top_right = s.right - 12.0

    hr = 142.0
    o = G.squircle(stem_x, 0.0, top_right + 12.0, asc + ov, rx=hr, ry=hr, k=k, r_bl=(0, 0), r_br=(0, 0), r_tr=(0, 0))
    i = G.squircle(stem_x + sv, -40.0, top_right + 60.0, asc + ov - sh, rx=max(hr - sv * 0.95, 16.0), ry=max(hr - sh * 0.95, 16.0), k=k * 0.95, r_bl=(0, 0), r_br=(0, 0), r_tr=(0, 0))
    hook = G.diff(G.diff(o, i), G.rect(stem_x + sv + 1.0, -50.0, top_right + 80.0, asc + ov - sh - 2.0))
    cross = G.rect(s.left + 20.0, xh - sh, top_right - 16.0, xh)

    if s.is_italic:
        tl = s.left - 8.0
        tr = 128.0
        to = G.squircle(tl, -172.0, stem_x + sv, 120.0, rx=tr, ry=tr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
        ti = G.squircle(tl - 40.0, -172.0 + sh, stem_x, 160.0, rx=max(tr - sv * 0.95, 16.0), ry=max(tr - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
        tail = G.diff(G.diff(to, ti), G.rect(tl - 60.0, -172.0 + sh + 2.0, stem_x - 1.0, 200.0))
        return _finish(G.union_all([hook, cross, tail]), s)

    return _finish(G.union_all([hook, cross]), s)


def build_g(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono signature clean single-story 'g' with flat-cut lower hook."""
    L, R = s.left + 4.0, s.right - 4.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 172.0, 164.0
    o = G.squircle(L, 2.0 - ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(L + sv, 2.0 - ov + sh, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tr=(0, 0), r_br=(0, 0))
    bowl = G.diff(o, i)

    hrx, hry = 176.0, 152.0
    do = G.squircle(L + 8.0, desc - ov, R, xh, rx=hrx, ry=hry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    di = G.squircle(L + 8.0 + sv, desc - ov + sh, R - sv, xh + 40.0, rx=max(hrx - sv * 0.95, 18.0), ry=max(hry - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0))
    hook = G.diff(G.diff(do, di), G.rect(L - 40.0, desc + 108.0, R - sv - 1.0, xh + 60.0))
    return _finish(G.union_all([bowl, hook]), s)


def build_h(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, asc)
    arch = G.arch_top_right(L, R, 108.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=164.0, ry=158.0, k=k)
    parts = [vstem, arch]
    if s.is_italic:
        parts.append(_italic_exit_foot(R - sv, sv, sh, ov))
    return _finish(G.union_all(parts), s)


def build_i(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    sv, sh = s.sv, s.sh
    stem_l = mx - sv * 0.42
    top_flag = G.rect(stem_l - 130.0, xh - sh, stem_l + sv, xh)
    dot_p = G.dot(stem_l + sv * 0.5, 690.0, sv * 1.40)
    if s.is_italic:
        return _finish(G.union_all([G.rect(stem_l, 108.0, stem_l + sv, xh), top_flag, _italic_exit_foot(stem_l, sv, sh, ov), dot_p]), s)
    bot_serif = G.rect(stem_l - 130.0, 0.0, stem_l + sv + 130.0, sh)
    return _finish(G.union_all([G.rect(stem_l, 0.0, stem_l + sv, xh), top_flag, bot_serif, dot_p]), s)


def build_j(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_r = mx + 92.0
    stem_l = stem_r - sv
    top_flag = G.rect(stem_l - 142.0, xh - sh, stem_r, xh)
    dot_p = G.dot(stem_l + sv * 0.5, 690.0, sv * 1.40)

    hl = s.left + 16.0
    hr = 148.0
    o = G.squircle(hl, desc - ov, stem_r, xh, rx=hr, ry=hr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
    i = G.squircle(hl - 40.0, desc - ov + sh, stem_l, xh + 40.0, rx=max(hr - sv * 0.95, 16.0), ry=max(hr - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
    hook = G.diff(G.diff(o, i), G.rect(hl - 60.0, desc - ov + sh + 2.0, stem_l - 1.0, xh + 60.0))
    return _finish(G.union_all([hook, top_flag, dot_p]), s)


def build_k(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 12.0, s.right - 2.0
    xh, asc = s.x_height, s.ascender
    sv, sd = s.sv, s.sd * 0.96
    vstem = G.rect(L, 0.0, L + sv, asc)
    jx, jy = L + sv * 0.65, xh * 0.40
    up = G.diag_bar(jx, jy, R - sd * 0.45, xh, sd, "horizontal")
    t = 0.28
    bx = jx + (R - sd * 0.45 - jx) * t
    by = jy + (xh - jy) * t
    dn = G.diag_bar(bx, by, R - sd * 0.40, 0.0, sd * 1.02, "horizontal")
    return _finish(G.intersect(G.union_all([vstem, up, dn]), G.rect(L, 0.0, R + 20.0, asc)), s)


def build_l(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono's signature unmistakable 'l': top-left flag + smooth curved bottom-right foot."""
    mx = s.mid_x
    asc, ov = s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.80
    top_flag = G.rect(stem_l - 122.0, asc - sh, stem_l + sv, asc)
    foot_r = s.right - 18.0
    fr = 136.0
    o = G.squircle(stem_l, -ov, foot_r, asc, rx=fr, ry=fr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(stem_l + sv, sh - ov, foot_r + 50.0, asc + 40.0, rx=max(fr - sv * 0.95, 16.0), ry=max(fr - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    body = G.diff(G.diff(o, i), G.rect(stem_l + sv + 1.0, sh - ov + 2.0, foot_r + 60.0, asc + 60.0))
    return _finish(G.union_all([body, top_flag]), s)


def build_m(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 4.0, s.advance - (s.wide_bearing - 4.0)
    xh, ov = s.x_height, s.overshoot
    sv = s.sv * 0.88
    sh = s.sh * 0.92
    k = s.super_k
    mid_l = s.mid_x - sv * 0.5
    vstem = G.rect(L, 0.0, L + sv, xh)
    a1 = G.arch_top_right(L, mid_l + sv, 0.0, xh + ov, sv, sh, rx=104.0, ry=134.0, k=k, join_drop=40.0)
    a2 = G.arch_top_right(mid_l, R, 108.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=104.0, ry=134.0, k=k, join_drop=40.0)
    parts = [vstem, a1, a2]
    if s.is_italic:
        parts.append(_italic_exit_foot(R - sv, sv, sh, ov))
    return _finish(G.union_all(parts), s)


def build_n(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, xh)
    arch = G.arch_top_right(L, R, 108.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=164.0, ry=158.0, k=k)
    parts = [vstem, arch]
    if s.is_italic:
        parts.append(_italic_exit_foot(R - sv, sv, sh, ov))
    return _finish(G.union_all(parts), s)


def build_o(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    xh, ov = s.x_height, s.overshoot
    return _finish(G.oval_ring(L, -ov, R, xh + ov, s.sv, s.sh, rx=180.0, ry=174.0, k=s.super_k), s)


def build_p(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 2.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, desc, L + sv, xh)
    rx, ry = 176.0, 170.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_q(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 4.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(R - sv, desc, R, xh)
    rx, ry = 176.0, 170.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tr=(0, 0), r_br=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_r(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono signature clean arched shoulder 'r' with crisp flat terminal."""
    L = s.left + 58.0
    R = s.right - 4.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, xh)
    arch = G.arch_top_right(L, R + 35.0, 0.0, xh + ov, sv, sh, rx=160.0, ry=158.0, k=k)
    arch = G.diff(arch, G.rect(L + sv + 38.0, -40.0, R + 80.0, xh - 108.0))
    arch = G.intersect(arch, G.rect(L, 0.0, R, xh + ov + 20.0))
    return _finish(G.union_all([vstem, arch]), s)


def build_s(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 10.0
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = xh + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = xh * 0.52
    xl_t, xr_t = L + sv * 0.5 + 10.0, R - sv * 0.5 - 8.0
    xl_b, xr_b = L + sv * 0.5, R - sv * 0.5
    cl = G.cubic_chain(
        (xr_t, xh - 116.0),
        [
            ((xr_t, top_y - 6.0), (mx + 124.0, top_y), (mx - 6.0, top_y)),
            ((mx - 124.0, top_y), (xl_t, top_y - 10.0), (xl_t, mid_y + 110.0)),
            ((xl_t, mid_y + 24.0), (xl_t + 40.0, mid_y + 12.0), (mx + 4.0, mid_y)),
            ((xr_b - 40.0, mid_y - 14.0), (xr_b, mid_y - 28.0), (xr_b, bot_y + 114.0)),
            ((xr_b, bot_y + 10.0), (mx + 130.0, bot_y), (mx + 4.0, bot_y)),
            ((mx - 130.0, bot_y), (xl_b, bot_y + 10.0), (xl_b, 128.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv * 0.97, sh * 0.97, cap=pathops.LineCap.BUTT_CAP), s)


def build_t(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    top_y = 694.0
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.78
    foot_r = s.right - 18.0
    fr = 136.0
    o = G.squircle(stem_l, -ov, foot_r, top_y, rx=fr, ry=fr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(stem_l + sv, sh - ov, foot_r + 50.0, top_y + 40.0, rx=max(fr - sv * 0.95, 16.0), ry=max(fr - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    body = G.diff(G.diff(o, i), G.rect(stem_l + sv + 1.0, sh - ov + 2.0, foot_r + 60.0, top_y + 60.0))
    cross = G.rect(s.left + 16.0, xh - sh, foot_r - 12.0, xh)
    return _finish(G.union_all([body, cross]), s)


def build_u(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right - 8.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    inv = G.arch_top_right(L, R, 0.0, xh + ov, sv, sh, rx=164.0, ry=158.0, k=k)
    inv = G.mirror_y(inv, xh * 0.5)
    inv = G.mirror_x(inv, s.mid_x)
    if s.is_italic:
        return _finish(G.union_all([inv, G.rect(R - sv, 108.0, R, xh), _italic_exit_foot(R - sv, sv, sh, ov)]), s)
    return _finish(G.union_all([inv, G.rect(R - sv, 0.0, R, xh)]), s)


def build_v(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 8.0, s.right + 8.0
    mx = s.mid_x
    xh = s.x_height
    sd, sv = s.sd * 0.97, s.sv
    apex_half = sv * 0.46
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.55, xh, mx - apex_half + sd * 0.28, 0.0, sd, "horizontal"),
        G.diag_bar(R - sd * 0.55, xh, mx + apex_half - sd * 0.28, 0.0, sd, "horizontal"),
        G.rect(mx - apex_half, 0.0, mx + apex_half, s.sh * 0.9),
    ]), s)


def build_w(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 10.0, s.advance - (s.wide_bearing - 10.0)
    mx = s.mid_x
    xh = s.x_height
    sd = s.sd * 0.87
    mid_top = xh * 0.84
    lx = L + (mx - L) * 0.48
    rx = R - (R - mx) * 0.48
    return _finish(G.intersect(G.union_all([
        G.diag_bar(L + sd * 0.52, xh, lx, 0.0, sd, "horizontal"),
        G.diag_bar(lx + sd * 0.14, 0.0, mx - sd * 0.14, mid_top, sd * 0.94, "horizontal"),
        G.diag_bar(mx + sd * 0.14, mid_top, rx - sd * 0.14, 0.0, sd * 0.94, "horizontal"),
        G.diag_bar(rx, 0.0, R - sd * 0.52, xh, sd, "horizontal"),
    ]), G.rect(L - 10.0, 0.0, R + 10.0, xh)), s)


def build_x(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    xh = s.x_height
    sd = s.sd * 0.96
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.55, 0.0, R - sd * 0.55, xh, sd, "horizontal"),
        G.diag_bar(L + sd * 0.55, xh, R - sd * 0.55, 0.0, sd, "horizontal"),
    ]), s)


def build_y(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono signature clean straight-diagonal 'y' with horizontal bottom turn."""
    L, R = s.left - 8.0, s.right + 8.0
    mx = s.mid_x
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sd, sh = s.sd * 0.96, s.sh
    d1 = G.diag_bar(L + sd * 0.52, xh, mx - sd * 0.12, 12.0, sd, "horizontal")
    cl = G.cubic_chain(
        (R - sd * 0.52, xh),
        [
            ((mx + 20.0, 62.0), (mx - 12.0, -52.0), (mx - 48.0, -148.0)),
            ((mx - 84.0, desc - ov + sh * 0.5), (mx - 134.0, desc - ov + sh * 0.5), (L + 22.0, desc - ov + sh * 0.5)),
        ],
    )
    sweep = G.stroke_aniso(cl, sd * 0.98, sh * 0.96, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.intersect(G.union_all([d1, sweep]), G.rect(L - 40.0, desc - ov - 20.0, R + 40.0, xh)), s)


def build_z(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    xh = s.x_height
    sh, sd = s.sh, s.sd * 0.96
    return _finish(G.intersect(G.union_all([
        G.rect(L, xh - sh, R, xh),
        G.rect(L, 0.0, R, sh),
        G.diag_bar(R - sd * 0.58, xh - sh * 0.35, L + sd * 0.58, sh * 0.35, sd, "horizontal"),
    ]), G.rect(L, 0.0, R, xh)), s)


# ---------------------------------------------------------------------------
# DIGITS 0 - 9 (JetBrains Mono center-dotted round zero DEFAULT; +zero slashed)
# ---------------------------------------------------------------------------

def build_zero(s: StyleConfig, slashed: bool = False) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=186.0, ry=192.0, k=s.super_k)
    if slashed:
        slash = G.diag_bar(L + s.sv * 0.72, 118.0, R - s.sv * 0.72, cap - 118.0, s.hair, "perp")
        outer_clip = G.squircle(L, -ov, R, cap + ov, rx=186.0, ry=192.0, k=s.super_k)
        return _finish(G.union_all([ring, G.intersect(slash, outer_clip)]), s)
    # JetBrains Mono's iconic centered circular dot inside stadium oval (halo-safe in Bold!)
    inner_w = (R - L) - 2.0 * s.sv
    dot_d = min(s.sv * 1.44, inner_w * 0.55)
    return _finish(G.union_all([ring, G.dot(s.mid_x, cap * 0.50, dot_d)]), s)


def build_one(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    stem_l = mx - sv * 0.34
    vstem = G.rect(stem_l, 0.0, stem_l + sv, cap)
    base = G.rect(s.left + 38.0, 0.0, s.right - 30.0, sh)
    flag_x = s.left + 44.0
    flag = G.polygon([
        (stem_l, cap),
        (stem_l + sv * 0.2, cap),
        (stem_l + sv * 0.2, cap - sh * 1.15),
        (flag_x, cap - 165.0),
        (flag_x, cap - 165.0 + sh * 1.08),
    ])
    return _finish(G.union_all([vstem, base, flag]), s)


def build_two(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = cap + ov - sh * 0.5
    xr, xl = R - sv * 0.5, L + sv * 0.5
    cl = G.cubic_chain(
        (xl + 4.0, cap - 180.0),
        [
            ((xl + 4.0, top_y - 6.0), (mx - 135.0, top_y), (mx, top_y)),
            ((mx + 138.0, top_y), (xr, top_y - 10.0), (xr, cap - 185.0)),
            ((xr, cap - 320.0), (mx + 22.0, 265.0), (L + sv * 0.48, sh * 0.52)),
        ],
    )
    return _finish(G.intersect(G.union_all([G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP), G.rect(L, 0.0, R, sh)]), G.rect(L, 0.0, R + 20.0, cap + ov + 10.0)), s)


def build_three(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, thin = s.sv, s.sh, s.thin
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = cap * 0.53
    xr_t, xr_b = R - sv * 0.5 - 16.0, R - sv * 0.5
    xl = L + sv * 0.5
    cl_t = G.cubic_chain(
        (xl + 14.0, cap - 144.0),
        [
            ((xl + 22.0, top_y - 6.0), (mx - 125.0, top_y), (mx - 6.0, top_y)),
            ((mx + 128.0, top_y), (xr_t, top_y - 10.0), (xr_t, mid_y + 162.0)),
            ((xr_t, mid_y + 14.0), (mx + 122.0, mid_y), (mx - 26.0, mid_y)),
        ],
    )
    cl_b = G.cubic_chain(
        (mx - 26.0, mid_y),
        [
            ((mx + 138.0, mid_y), (xr_b, mid_y - 16.0), (xr_b, bot_y + 172.0)),
            ((xr_b, bot_y + 10.0), (mx + 138.0, bot_y), (mx - 4.0, bot_y)),
            ((mx - 134.0, bot_y), (xl, bot_y + 10.0), (xl, 158.0)),
        ],
    )
    return _finish(G.union_all([
        G.stroke_aniso(cl_t, sv * 0.97, sh * 0.97, cap=pathops.LineCap.BUTT_CAP),
        G.stroke_aniso(cl_b, sv * 0.98, sh * 0.98, cap=pathops.LineCap.BUTT_CAP),
        G.bar(mx - 28.0, mx + 46.0, mid_y, thin),
    ]), s)


def build_four(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 4.0)
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    stem_x = R - 110.0 - sv * 0.5
    bar_y = 215.0
    return _finish(G.intersect(G.union_all([
        G.rect(stem_x, 0.0, stem_x + sv, cap),
        G.rect(L, bar_y - sh * 0.5, R, bar_y + sh * 0.5),
        G.diag_bar(L + sd * 0.45, bar_y + sh * 0.15, stem_x + sv * 0.35, cap, sd * 0.96, "horizontal"),
    ]), G.rect(L, 0.0, R, cap)), s)


def build_five(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_bar = G.rect(L + 14.0, cap - sh, R - 16.0, cap)
    upper_stem = G.rect(L + 14.0, 368.0, L + 14.0 + sv * 0.94, cap)
    belly_top = 456.0
    bot_y = -ov + sh * 0.5
    xr, xl = R - sv * 0.5, L + sv * 0.5
    cl = G.cubic_chain(
        (L + 14.0 + sv * 0.45, 378.0),
        [
            ((L + 84.0, belly_top - sh * 0.5), (mx + 128.0, belly_top - sh * 0.5), (xr, belly_top - 136.0)),
            ((xr, bot_y + 12.0), (mx + 140.0, bot_y), (mx, bot_y)),
            ((mx - 134.0, bot_y), (xl, bot_y + 12.0), (xl, 162.0)),
        ],
    )
    return _finish(G.union_all([top_bar, upper_stem, G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)]), s)


def build_six(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono signature clean straight-angled upper spine meeting stadium bowl."""
    L, R = s.left + 4.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl = G.oval_ring(L, -ov, R, 444.0, sv, sh, rx=182.0, ry=166.0, k=k)
    top_y = cap + ov - sh * 0.5
    xl = L + sv * 0.5
    # Signature JetBrains Mono straighter diagonal neck rising cleanly to top-right
    cl = G.cubic_chain(
        (xl + 2.0, 255.0),
        [
            ((xl + 16.0, 485.0), (mx - 36.0, cap - sh * 0.50), (mx + 122.0, cap - sh * 0.50)),
        ],
    )
    return _finish(G.intersect(G.union_all([bowl, G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)]), G.rect(L, -ov - 10.0, R, cap + ov)), s)


def build_seven(s: StyleConfig) -> pathops.Path:
    """JetBrains Mono signature clean straight-sweeping '7' (no left hook)."""
    L, R = s.left + 6.0, s.right - 6.0
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    top = G.rect(L, cap - sh, R, cap)
    cl = G.cubic_chain(
        (R - sv * 0.46, cap - sh * 0.42),
        [((R - 86.0, cap * 0.58), (228.0, cap * 0.32), (208.0, 0.0))],
    )
    return _finish(G.intersect(G.union_all([top, G.stroke_aniso(cl, sv * 1.02, sh, cap=pathops.LineCap.BUTT_CAP)]), G.rect(L, 0.0, R, cap)), s)


def build_eight(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k
    mid_y = cap * 0.525
    inset = 20.0
    upper = G.oval_ring(L + inset, mid_y - thin * 0.52, R - inset, cap + ov, sv * 0.96, sh * 0.94, rx=156.0, ry=140.0, k=k)
    lower = G.oval_ring(L, -ov, R, mid_y + thin * 0.52, sv, sh * 0.96, rx=180.0, ry=154.0, k=k)
    return _finish(G.union_all([upper, lower]), s)


def build_nine(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl = G.oval_ring(L, -ov, R, 444.0, sv, sh, rx=182.0, ry=166.0, k=k)
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (xl + 2.0, 255.0),
        [((xl + 16.0, 485.0), (mx - 36.0, cap - sh * 0.50), (mx + 122.0, cap - sh * 0.50))],
    )
    six_u = G.intersect(G.union_all([bowl, G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)]), G.rect(L, -ov - 10.0, R, cap + ov))
    return _finish(G.rotate(six_u, 180.0, mx, cap * 0.5), s)


def build_all_latin(s: StyleConfig) -> dict[str, pathops.Path]:
    return {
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
        "zero": build_zero(s, slashed=False),
        "zero.slashed": build_zero(s, slashed=True),
        "one": build_one(s), "two": build_two(s), "three": build_three(s),
        "four": build_four(s), "five": build_five(s), "six": build_six(s),
        "seven": build_seven(s), "eight": build_eight(s), "nine": build_nine(s),
    }
