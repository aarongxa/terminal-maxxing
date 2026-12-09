"""Core Latin glyphs (A-Z, a-z, 0-9) for Carbon Mono.

Compact 540u retro-technical neo-grotesque proportions (Berkeley Mono x Iosevka
x PragmataPro DNA):
- Taut rectilinear bowls (super_k = 0.68, crisp flat vertical/horizontal planes)
- Crisp square-cut dots (i, j, dotted zero)
- Dotted zero DEFAULT (with slashed zero alternate via +zero / +ss01)
- Symmetrical slab-footed 'l' & 'i', flat-flagged '1', top-hooked straight-leg '7'
- True 10-degree technical italics (single-story italic 'a', tailed italic 'f', crisp exit bevels)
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


def _italic_tech_foot(x_stem_left: float, sv: float, sh: float) -> pathops.Path:
    """Crisp compact angled technical exit foot for Carbon Mono Italic."""
    x0 = x_stem_left
    return G.polygon([
        (x0, 90.0),
        (x0 + sv, 90.0),
        (x0 + sv, sh * 0.95),
        (x0 + sv + 42.0, sh * 0.95),
        (x0 + sv + 32.0, 0.0),
        (x0 + 18.0, 0.0),
    ])


# ---------------------------------------------------------------------------
# UPPERCASE A - Z (540u compact cell, cap height 740)
# ---------------------------------------------------------------------------

def build_A(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    apex_half = sv * 0.48
    left_leg = G.diag_bar(L + sd * 0.54, 0.0, mx - apex_half + sd * 0.28, cap, sd, "horizontal")
    right_leg = G.diag_bar(R - sd * 0.54, 0.0, mx + apex_half - sd * 0.28, cap, sd, "horizontal")
    top_cap = G.rect(mx - apex_half, cap - sh, mx + apex_half, cap)
    cross = G.bar(L + 72.0, R - 72.0, cap * 0.295, sh * 0.96)
    return _finish(G.union_all([left_leg, right_leg, top_cap, cross]), s)


def build_B(s: StyleConfig) -> pathops.Path:
    L = s.left + 8.0
    R_bot = s.right - 2.0
    R_top = R_bot - 20.0
    cap = s.cap_height
    mid = cap * 0.53
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k

    vstem = G.rect(L, 0.0, L + sv, cap)
    tr = 115.0
    top_o = G.squircle(L, mid - thin * 0.5, R_top, cap, rx=tr, ry=tr, k=k, r_tl=(0, 0), r_bl=(0, 0))
    top_i = G.squircle(L + sv, mid + thin * 0.5, R_top - sv, cap - sh, rx=max(tr - sv * 0.95, 14.0), ry=max(tr - sh * 0.95, 14.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    br = 128.0
    bot_o = G.squircle(L, 0.0, R_bot, mid + thin * 0.5, rx=br, ry=br, k=k, r_tl=(0, 0), r_bl=(0, 0))
    bot_i = G.squircle(L + sv, sh, R_bot - sv, mid - thin * 0.5, rx=max(br - sv * 0.95, 14.0), ry=max(br - sh * 0.95, 14.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(top_o, top_i), G.diff(bot_o, bot_i)]), s)


def build_C(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=148.0, ry=158.0, k=s.super_k)
    cut = G.rect(s.mid_x + 22.0, cap * 0.255, R + 40.0, cap * 0.745)
    return _finish(G.diff(ring, cut), s)


def build_D(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 165.0, 185.0
    outer = G.squircle(L, 0.0, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(L + sv, sh, R - sv, cap - sh, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.diff(outer, inner), s)


def build_E(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 8.0, s.advance - (s.narrow_bearing - 14.0)
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    return _finish(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(L, cap - sh, R, cap),
        G.bar(L, R - 28.0, cap * 0.525, sh * 0.95),
        G.rect(L, 0.0, R, sh),
    ]), s)


def build_F(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 6.0, s.advance - (s.narrow_bearing - 16.0)
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    return _finish(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(L, cap - sh, R, cap),
        G.bar(L, R - 34.0, cap * 0.51, sh * 0.95),
    ]), s)


def build_G(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    ring = G.oval_ring(L, -ov, R, cap + ov, sv, sh, rx=148.0, ry=158.0, k=s.super_k)
    cut = G.rect(s.mid_x + 20.0, cap * 0.45, R + 40.0, cap * 0.745)
    base = G.diff(ring, cut)
    bar_y = cap * 0.46
    spur = G.rect(s.mid_x + 2.0, bar_y - sh, R, bar_y)
    return _finish(G.union_all([base, spur, G.rect(R - sv, 80.0, R, bar_y)]), s)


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
    serif_half = 148.0
    return _finish(G.union_all([
        G.stem(mx, 0.0, cap, s.sv),
        G.rect(mx - serif_half, cap - s.sh, mx + serif_half, cap),
        G.rect(mx - serif_half, 0.0, mx + serif_half, s.sh),
    ]), s)


def build_J(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 18.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    top_serif = G.rect(s.mid_x - 72.0, cap - sh, R + 28.0, cap)
    rx, ry = 135.0, 145.0
    outer = G.squircle(L, -ov, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    inner = G.squircle(L + sv, sh - ov, R - sv, cap + 40.0, rx=max(rx - sv * 0.95, 16.0), ry=max(ry - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0))
    body = G.diff(G.diff(outer, inner), G.rect(L - 40.0, 210.0, R - sv - 10.0, cap + 60.0))
    return _finish(G.union_all([body, top_serif]), s)


def build_K(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 8.0, s.right + 2.0
    cap = s.cap_height
    sv, sd = s.sv, s.sd
    vstem = G.rect(L, 0.0, L + sv, cap)
    join_x = L + sv * 0.65
    join_y = cap * 0.39
    upper = G.diag_bar(join_x, join_y, R - sd * 0.45, cap, sd, "horizontal")
    t = 0.25
    bx = join_x + (R - sd * 0.45 - join_x) * t
    by = join_y + (cap - join_y) * t
    lower = G.diag_bar(bx, by, R - sd * 0.42, 0.0, sd * 1.02, "horizontal")
    return _finish(G.intersect(G.union_all([vstem, upper, lower]), G.rect(L, 0.0, R + 20.0, cap)), s)


def build_L(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 2.0, s.advance - (s.narrow_bearing - 20.0)
    cap = s.cap_height
    return _finish(G.union_all([G.rect(L, 0.0, L + s.sv, cap), G.rect(L, 0.0, R, s.sh)]), s)


def build_M(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing, s.advance - s.wide_bearing
    mx = s.mid_x
    cap = s.cap_height
    sv = s.sv * 0.93
    sd = s.sd * 0.88
    apex_y = 148.0
    left_s = G.rect(L, 0.0, L + sv, cap)
    right_s = G.rect(R - sv, 0.0, R, cap)
    d1 = G.diag_bar(L + sv * 0.52, cap, mx - sd * 0.22, apex_y, sd, "horizontal")
    d2 = G.diag_bar(R - sv * 0.52, cap, mx + sd * 0.22, apex_y, sd, "horizontal")
    fill = G.rect(mx - sd * 0.42, apex_y, mx + sd * 0.42, apex_y + s.sh * 0.85)
    return _finish(G.intersect(G.union_all([left_s, right_s, d1, d2, fill]), G.rect(L, 0.0, R, cap)), s)


def build_N(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap = s.cap_height
    sv, sd = s.sv, s.sd * 0.95
    return _finish(G.intersect(G.union_all([
        G.rect(L, 0.0, L + sv, cap),
        G.rect(R - sv, 0.0, R, cap),
        G.diag_bar(L + sv * 0.52, cap, R - sv * 0.52, 0.0, sd, "horizontal"),
    ]), G.rect(L, 0.0, R, cap)), s)


def build_O(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    cap, ov = s.cap_height, s.overshoot
    return _finish(G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=152.0, ry=165.0, k=s.super_k), s)


def build_P(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 10.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl_bot = cap * 0.41
    vstem = G.rect(L, 0.0, L + sv, cap)
    r = 132.0
    outer = G.squircle(L, bowl_bot, R, cap, rx=r, ry=r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(L + sv, bowl_bot + sh, R - sv, cap - sh, rx=max(r - sv * 0.95, 16.0), ry=max(r - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(outer, inner)]), s)


def build_Q(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=152.0, ry=165.0, k=s.super_k)
    tail = G.diag_bar(290.0, 170.0, R - 16.0, -90.0, s.sd * 0.94, "horizontal")
    return _finish(G.union_all([ring, tail]), s)


def build_R(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 12.0, s.right + 2.0
    cap = s.cap_height
    sv, sh, sd, k = s.sv, s.sh, s.sd, s.super_k
    bowl_bot = cap * 0.43
    vstem = G.rect(L, 0.0, L + sv, cap)
    r = 128.0
    outer = G.squircle(L, bowl_bot, R - 6.0, cap, rx=r, ry=r, k=k, r_tl=(0, 0), r_bl=(0, 0))
    inner = G.squircle(L + sv, bowl_bot + sh, R - 6.0 - sv, cap - sh, rx=max(r - sv * 0.95, 16.0), ry=max(r - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    leg = G.diag_bar(L + sv + 128.0, bowl_bot + sh * 0.65, R - sd * 0.42, 0.0, sd, "horizontal")
    return _finish(G.union_all([vstem, G.diff(outer, inner), leg]), s)


def build_S(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = cap * 0.525
    xl_t = L + sv * 0.5 + 10.0
    xr_t = R - sv * 0.5 - 10.0
    xl_b = L + sv * 0.5
    xr_b = R - sv * 0.5

    cl = G.cubic_chain(
        (xr_t, cap - 150.0),
        [
            ((xr_t, top_y - 4.0), (mx + 125.0, top_y), (mx - 4.0, top_y)),
            ((mx - 125.0, top_y), (xl_t, top_y - 6.0), (xl_t, mid_y + 148.0)),
            ((xl_t, mid_y + 26.0), (xl_t + 36.0, mid_y + 12.0), (mx + 4.0, mid_y)),
            ((xr_b - 36.0, mid_y - 14.0), (xr_b, mid_y - 30.0), (xr_b, bot_y + 152.0)),
            ((xr_b, bot_y + 6.0), (mx + 132.0, bot_y), (mx + 2.0, bot_y)),
            ((mx - 132.0, bot_y), (xl_b, bot_y + 6.0), (xl_b, 170.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv * 0.97, sh * 0.98, cap=pathops.LineCap.BUTT_CAP), s)


def build_T(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    cap = s.cap_height
    return _finish(G.union_all([G.rect(L, cap - s.sh, R, cap), G.stem(s.mid_x, 0.0, cap, s.sv)]), s)


def build_U(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 148.0, 158.0
    outer = G.squircle(L, -ov, R, cap, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    inner = G.squircle(L + sv, sh - ov, R - sv, cap + 40.0, rx=max(rx - sv * 0.95, 18.0), ry=max(ry - sh * 0.95, 18.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0))
    return _finish(G.diff(outer, inner), s)


def build_V(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 6.0)
    mx = s.mid_x
    cap = s.cap_height
    sd, sv = s.sd, s.sv
    apex_half = sv * 0.46
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.54, cap, mx - apex_half + sd * 0.28, 0.0, sd, "horizontal"),
        G.diag_bar(R - sd * 0.54, cap, mx + apex_half - sd * 0.28, 0.0, sd, "horizontal"),
        G.rect(mx - apex_half, 0.0, mx + apex_half, s.sh),
    ]), s)


def build_W(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 8.0, s.advance - (s.wide_bearing - 8.0)
    mx = s.mid_x
    cap = s.cap_height
    sd = s.sd * 0.86
    mid_top = cap * 0.78
    lx = L + (mx - L) * 0.48
    rx = R - (R - mx) * 0.48
    return _finish(G.intersect(G.union_all([
        G.diag_bar(L + sd * 0.50, cap, lx, 0.0, sd, "horizontal"),
        G.diag_bar(lx + sd * 0.14, 0.0, mx - sd * 0.14, mid_top, sd * 0.93, "horizontal"),
        G.diag_bar(mx + sd * 0.14, mid_top, rx - sd * 0.14, 0.0, sd * 0.93, "horizontal"),
        G.diag_bar(rx, 0.0, R - sd * 0.50, cap, sd, "horizontal"),
    ]), G.rect(L - 10.0, 0.0, R + 10.0, cap)), s)


def build_X(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 4.0, s.right + 4.0
    cap = s.cap_height
    sd = s.sd * 0.96
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.54, 0.0, R - sd * 0.54, cap, sd, "horizontal"),
        G.diag_bar(L + sd * 0.54, cap, R - sd * 0.54, 0.0, sd, "horizontal"),
    ]), s)


def build_Y(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 4.0, s.advance - (s.wide_bearing + 4.0)
    mx = s.mid_x
    cap = s.cap_height
    sv, sd = s.sv, s.sd
    fork_y = cap * 0.43
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.54, cap, mx - sv * 0.14, fork_y, sd, "horizontal"),
        G.diag_bar(R - sd * 0.54, cap, mx + sv * 0.14, fork_y, sd, "horizontal"),
        G.stem(mx, 0.0, fork_y + s.sh * 0.6, sv),
    ]), s)


def build_Z(s: StyleConfig) -> pathops.Path:
    L, R = s.narrow_bearing - 14.0, s.advance - (s.narrow_bearing - 14.0)
    cap = s.cap_height
    sh, sd = s.sh, s.sd
    return _finish(G.intersect(G.union_all([
        G.rect(L, cap - sh, R, cap),
        G.rect(L, 0.0, R, sh),
        G.diag_bar(R - sd * 0.56, cap - sh * 0.35, L + sd * 0.56, sh * 0.35, sd, "horizontal"),
    ]), G.rect(L, 0.0, R, cap)), s)


# ---------------------------------------------------------------------------
# LOWERCASE a - z (compact 540u cell, x-height = 540, asc = 765, desc = -225)
# ---------------------------------------------------------------------------

def build_a(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k

    if s.is_italic:
        # Sleek single-story technical italic 'a'
        bowl = G.oval_ring(L, -ov, R, xh + ov, sv, sh, rx=130.0, ry=132.0, k=k)
        vstem = G.rect(R - sv, 75.0, R, xh)
        foot = _italic_tech_foot(R - sv, sv, sh)
        return _finish(G.union_all([bowl, vstem, foot]), s)

    # Compact rectilinear double-story 'a'
    arch_o = G.squircle(L + 14.0, 0.0, R, xh + ov, rx=126.0, ry=126.0, k=k, r_bl=(0, 0), r_br=(0, 0))
    arch_i = G.squircle(L + 14.0 + sv, -40.0, R - sv, xh + ov - sh, rx=max(126.0 - sv * 0.95, 14.0), ry=max(126.0 - sh * 0.95, 14.0), k=k * 0.94, r_bl=(0, 0), r_br=(0, 0))
    arch = G.diff(G.diff(arch_o, arch_i), G.rect(L - 40.0, -50.0, L + 14.0 + sv + 20.0, xh - 145.0))

    bowl_top = 308.0
    brx, bry = 118.0, 114.0
    b_o = G.squircle(L, -ov, R, bowl_top, rx=brx, ry=bry, k=k, r_tr=(0, 0), r_br=(0, 0))
    b_i = G.squircle(L + sv, sh - ov, R - sv, bowl_top - thin, rx=max(brx - sv * 0.95, 14.0), ry=max(bry - thin * 0.95, 14.0), k=k * 0.94, r_tr=(0, 0), r_br=(0, 0))
    return _finish(G.union_all([arch, G.diff(b_o, b_i)]), s)


def build_b(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 2.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, asc)
    rx, ry = 138.0, 138.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 16.0), ry=max(ry - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_c(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    xh, ov = s.x_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, xh + ov, s.sv, s.sh, rx=138.0, ry=138.0, k=s.super_k)
    cut = G.rect(s.mid_x + 22.0, xh * 0.27, R + 40.0, xh * 0.73)
    return _finish(G.diff(ring, cut), s)


def build_d(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 4.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 138.0, 138.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 16.0), ry=max(ry - sh * 0.95, 16.0), k=k * 0.95, r_tr=(0, 0), r_br=(0, 0))
    if s.is_italic:
        return _finish(G.union_all([G.rect(R - sv, 75.0, R, asc), G.diff(o, i), _italic_tech_foot(R - sv, sv, sh)]), s)
    return _finish(G.union_all([G.rect(R - sv, 0.0, R, asc), G.diff(o, i)]), s)


def build_e(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, thin = s.sv, s.sh, s.thin
    ring = G.oval_ring(L, -ov, R, xh + ov, sv, sh, rx=138.0, ry=138.0, k=s.super_k)
    bar_y = xh * 0.515
    base = G.diff(ring, G.rect(s.mid_x + 22.0, xh * 0.25, R + 40.0, bar_y))
    cross = G.rect(L + sv * 0.5, bar_y - thin * 0.5, R, bar_y + thin * 0.5)
    outer_clip = G.squircle(L, -ov, R, xh + ov, rx=138.0, ry=138.0, k=s.super_k)
    return _finish(G.intersect(G.union_all([base, cross]), outer_clip), s)


def build_f(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_x = mx - sv * 0.62
    top_right = s.right - 10.0

    hr = 108.0  # Taut industrial hook
    o = G.squircle(stem_x, 0.0, top_right + 12.0, asc + ov, rx=hr, ry=hr, k=k, r_bl=(0, 0), r_br=(0, 0), r_tr=(0, 0))
    i = G.squircle(stem_x + sv, -40.0, top_right + 60.0, asc + ov - sh, rx=max(hr - sv * 0.95, 14.0), ry=max(hr - sh * 0.95, 14.0), k=k * 0.95, r_bl=(0, 0), r_br=(0, 0), r_tr=(0, 0))
    hook = G.diff(G.diff(o, i), G.rect(stem_x + sv + 1.0, -50.0, top_right + 80.0, asc + ov - sh - 2.0))
    cross = G.rect(s.left + 16.0, xh - sh, top_right - 10.0, xh)

    if s.is_italic:
        tl = s.left - 8.0
        tr = 104.0
        to = G.squircle(tl, -168.0, stem_x + sv, 120.0, rx=tr, ry=tr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
        ti = G.squircle(tl - 40.0, -168.0 + sh, stem_x, 160.0, rx=max(tr - sv * 0.95, 14.0), ry=max(tr - sh * 0.95, 14.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
        tail = G.diff(G.diff(to, ti), G.rect(tl - 60.0, -168.0 + sh + 2.0, stem_x - 1.0, 200.0))
        return _finish(G.union_all([hook, cross, tail]), s)

    return _finish(G.union_all([hook, cross]), s)


def build_g(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    rx, ry = 136.0, 134.0
    o = G.squircle(L, 4.0 - ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(L + sv, 4.0 - ov + sh, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 14.0), ry=max(ry - sh * 0.95, 14.0), k=k * 0.95, r_tr=(0, 0), r_br=(0, 0))
    bowl = G.diff(o, i)

    hrx, hry = 136.0, 128.0
    do = G.squircle(L + 6.0, desc - ov, R, xh, rx=hrx, ry=hry, k=k, r_tl=(0, 0), r_tr=(0, 0))
    di = G.squircle(L + 6.0 + sv, desc - ov + sh, R - sv, xh + 40.0, rx=max(hrx - sv * 0.95, 14.0), ry=max(hry - sh * 0.95, 14.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0))
    hook = G.diff(G.diff(do, di), G.rect(L - 40.0, desc + 102.0, R - sv - 1.0, xh + 60.0))
    return _finish(G.union_all([bowl, hook]), s)


def build_h(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    xh, asc, ov = s.x_height, s.ascender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, asc)
    arch = G.arch_top_right(L, R, 75.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=132.0, ry=132.0, k=k)
    parts = [vstem, arch]
    if s.is_italic:
        parts.append(_italic_tech_foot(R - sv, sv, sh))
    return _finish(G.union_all(parts), s)


def build_i(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh = s.x_height
    sv, sh = s.sv, s.sh
    stem_l = mx - sv * 0.44
    top_flag = G.rect(stem_l - 110.0, xh - sh, stem_l + sv, xh)
    dot_p = G.dot(stem_l + sv * 0.5, 696.0, sv * 1.42)
    if s.is_italic:
        return _finish(G.union_all([G.rect(stem_l, 75.0, stem_l + sv, xh), top_flag, _italic_tech_foot(stem_l, sv, sh), dot_p]), s)
    bot_slab = G.rect(stem_l - 112.0, 0.0, stem_l + sv + 112.0, sh)
    return _finish(G.union_all([G.rect(stem_l, 0.0, stem_l + sv, xh), top_flag, bot_slab, dot_p]), s)


def build_j(s: StyleConfig) -> pathops.Path:
    mx = s.mid_x
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_r = mx + 78.0
    stem_l = stem_r - sv
    top_flag = G.rect(stem_l - 122.0, xh - sh, stem_r, xh)
    dot_p = G.dot(stem_l + sv * 0.5, 696.0, sv * 1.42)

    hl = s.left + 14.0
    hr = 114.0
    o = G.squircle(hl, desc - ov, stem_r, xh, rx=hr, ry=hr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
    i = G.squircle(hl - 40.0, desc - ov + sh, stem_l, xh + 40.0, rx=max(hr - sv * 0.95, 14.0), ry=max(hr - sh * 0.95, 14.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_bl=(0, 0))
    hook = G.diff(G.diff(o, i), G.rect(hl - 60.0, desc - ov + sh + 2.0, stem_l - 1.0, xh + 60.0))
    return _finish(G.union_all([hook, top_flag, dot_p]), s)


def build_k(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 2.0
    xh, asc = s.x_height, s.ascender
    sv, sd = s.sv, s.sd * 0.95
    vstem = G.rect(L, 0.0, L + sv, asc)
    jx, jy = L + sv * 0.65, xh * 0.40
    up = G.diag_bar(jx, jy, R - sd * 0.45, xh, sd, "horizontal")
    t = 0.26
    bx = jx + (R - sd * 0.45 - jx) * t
    by = jy + (xh - jy) * t
    dn = G.diag_bar(bx, by, R - sd * 0.40, 0.0, sd * 1.02, "horizontal")
    return _finish(G.intersect(G.union_all([vstem, up, dn]), G.rect(L, 0.0, R + 20.0, asc)), s)


def build_l(s: StyleConfig) -> pathops.Path:
    """Signature Carbon Mono technical 'l': tall 765u stem, crisp top-left flag, symmetrical slab base."""
    mx = s.mid_x
    asc = s.ascender
    sv, sh = s.sv, s.sh
    stem_l = mx - sv * 0.48
    vstem = G.rect(stem_l, 0.0, stem_l + sv, asc)
    top_flag = G.rect(stem_l - 112.0, asc - sh, stem_l + sv, asc)
    if s.is_italic:
        return _finish(G.union_all([G.rect(stem_l, 75.0, stem_l + sv, asc), top_flag, _italic_tech_foot(stem_l, sv, sh)]), s)
    bot_slab = G.rect(stem_l - 88.0, 0.0, stem_l + sv + 126.0, sh)
    return _finish(G.union_all([vstem, top_flag, bot_slab]), s)


def build_m(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 4.0, s.advance - (s.wide_bearing - 4.0)
    xh, ov = s.x_height, s.overshoot
    sv = s.sv * 0.86
    sh = s.sh * 0.90
    k = s.super_k
    mid_l = s.mid_x - sv * 0.5
    vstem = G.rect(L, 0.0, L + sv, xh)
    a1 = G.arch_top_right(L, mid_l + sv, 0.0, xh + ov, sv, sh, rx=84.0, ry=112.0, k=k, join_drop=36.0)
    a2 = G.arch_top_right(mid_l, R, 75.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=84.0, ry=112.0, k=k, join_drop=36.0)
    parts = [vstem, a1, a2]
    if s.is_italic:
        parts.append(_italic_tech_foot(R - sv, sv, sh))
    return _finish(G.union_all(parts), s)


def build_n(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, xh)
    arch = G.arch_top_right(L, R, 75.0 if s.is_italic else 0.0, xh + ov, sv, sh, rx=132.0, ry=132.0, k=k)
    parts = [vstem, arch]
    if s.is_italic:
        parts.append(_italic_tech_foot(R - sv, sv, sh))
    return _finish(G.union_all(parts), s)


def build_o(s: StyleConfig) -> pathops.Path:
    L, R = s.left, s.right
    xh, ov = s.x_height, s.overshoot
    return _finish(G.oval_ring(L, -ov, R, xh + ov, s.sv, s.sh, rx=142.0, ry=142.0, k=s.super_k), s)


def build_p(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 2.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, desc, L + sv, xh)
    rx, ry = 138.0, 138.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tl=(0, 0), r_bl=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 16.0), ry=max(ry - sh * 0.95, 16.0), k=k * 0.95, r_tl=(0, 0), r_bl=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_q(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 4.0
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(R - sv, desc, R, xh)
    rx, ry = 138.0, 138.0
    o = G.squircle(L, -ov, R, xh + ov, rx=rx, ry=ry, k=k, r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(L + sv, sh - ov, R - sv, xh + ov - sh, rx=max(rx - sv * 0.95, 16.0), ry=max(ry - sh * 0.95, 16.0), k=k * 0.95, r_tr=(0, 0), r_br=(0, 0))
    return _finish(G.union_all([vstem, G.diff(o, i)]), s)


def build_r(s: StyleConfig) -> pathops.Path:
    L = s.left + 48.0
    R = s.right - 4.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    vstem = G.rect(L, 0.0, L + sv, xh)
    arch = G.arch_top_right(L, R + 32.0, 0.0, xh + ov, sv, sh, rx=126.0, ry=126.0, k=k)
    arch = G.diff(arch, G.rect(L + sv + 32.0, -40.0, R + 80.0, xh - 102.0))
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
    xl_t = L + sv * 0.5 + 10.0
    xr_t = R - sv * 0.5 - 8.0
    xl_b = L + sv * 0.5
    xr_b = R - sv * 0.5

    cl = G.cubic_chain(
        (xr_t, xh - 112.0),
        [
            ((xr_t, top_y - 4.0), (mx + 114.0, top_y), (mx - 4.0, top_y)),
            ((mx - 114.0, top_y), (xl_t, top_y - 6.0), (xl_t, mid_y + 108.0)),
            ((xl_t, mid_y + 20.0), (xl_t + 34.0, mid_y + 10.0), (mx + 4.0, mid_y)),
            ((xr_b - 34.0, mid_y - 12.0), (xr_b, mid_y - 24.0), (xr_b, bot_y + 112.0)),
            ((xr_b, bot_y + 6.0), (mx + 118.0, bot_y), (mx + 2.0, bot_y)),
            ((mx - 118.0, bot_y), (xl_b, bot_y + 6.0), (xl_b, 126.0)),
        ],
    )
    return _finish(G.stroke_aniso(cl, sv * 0.96, sh * 0.96, cap=pathops.LineCap.BUTT_CAP), s)


def build_t(s: StyleConfig) -> pathops.Path:
    """Taut industrial 't': crisp flat-cut top and short-radius rectilinear foot."""
    mx = s.mid_x
    xh, ov = s.x_height, s.overshoot
    top_y = 692.0
    sv, sh, k = s.sv, s.sh, s.super_k
    stem_l = mx - sv * 0.72
    foot_r = s.right - 16.0
    fr = 98.0  # Taut architectural foot radius
    o = G.squircle(stem_l, -ov, foot_r, top_y, rx=fr, ry=fr, k=k, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    i = G.squircle(stem_l + sv, sh - ov, foot_r + 50.0, top_y + 40.0, rx=max(fr - sv * 0.95, 14.0), ry=max(fr - sh * 0.95, 14.0), k=k * 0.95, r_tl=(0, 0), r_tr=(0, 0), r_br=(0, 0))
    body = G.diff(G.diff(o, i), G.rect(stem_l + sv + 1.0, sh - ov + 2.0, foot_r + 60.0, top_y + 60.0))
    cross = G.rect(s.left + 16.0, xh - sh, foot_r - 8.0, xh)
    return _finish(G.union_all([body, cross]), s)


def build_u(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    xh, ov = s.x_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    inv = G.arch_top_right(L, R, 0.0, xh + ov, sv, sh, rx=132.0, ry=132.0, k=k)
    inv = G.mirror_y(inv, xh * 0.5)
    inv = G.mirror_x(inv, s.mid_x)
    if s.is_italic:
        return _finish(G.union_all([inv, G.rect(R - sv, 75.0, R, xh), _italic_tech_foot(R - sv, sv, sh)]), s)
    return _finish(G.union_all([inv, G.rect(R - sv, 0.0, R, xh)]), s)


def build_v(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 6.0, s.right + 6.0
    mx = s.mid_x
    xh = s.x_height
    sd, sv = s.sd * 0.96, s.sv
    apex_half = sv * 0.44
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.54, xh, mx - apex_half + sd * 0.28, 0.0, sd, "horizontal"),
        G.diag_bar(R - sd * 0.54, xh, mx + apex_half - sd * 0.28, 0.0, sd, "horizontal"),
        G.rect(mx - apex_half, 0.0, mx + apex_half, s.sh * 0.9),
    ]), s)


def build_w(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing - 8.0, s.advance - (s.wide_bearing - 8.0)
    mx = s.mid_x
    xh = s.x_height
    sd = s.sd * 0.85
    mid_top = xh * 0.82
    lx = L + (mx - L) * 0.48
    rx = R - (R - mx) * 0.48
    return _finish(G.intersect(G.union_all([
        G.diag_bar(L + sd * 0.50, xh, lx, 0.0, sd, "horizontal"),
        G.diag_bar(lx + sd * 0.14, 0.0, mx - sd * 0.14, mid_top, sd * 0.92, "horizontal"),
        G.diag_bar(mx + sd * 0.14, mid_top, rx - sd * 0.14, 0.0, sd * 0.92, "horizontal"),
        G.diag_bar(rx, 0.0, R - sd * 0.50, xh, sd, "horizontal"),
    ]), G.rect(L - 10.0, 0.0, R + 10.0, xh)), s)


def build_x(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 2.0, s.right + 2.0
    xh = s.x_height
    sd = s.sd * 0.95
    return _finish(G.union_all([
        G.diag_bar(L + sd * 0.54, 0.0, R - sd * 0.54, xh, sd, "horizontal"),
        G.diag_bar(L + sd * 0.54, xh, R - sd * 0.54, 0.0, sd, "horizontal"),
    ]), s)


def build_y(s: StyleConfig) -> pathops.Path:
    L, R = s.left - 6.0, s.right + 6.0
    mx = s.mid_x
    xh, desc, ov = s.x_height, s.descender, s.overshoot
    sd, sh = s.sd * 0.95, s.sh
    d1 = G.diag_bar(L + sd * 0.50, xh, mx - sd * 0.10, 12.0, sd, "horizontal")
    # Crisp technical straight-diagonal 'y' with compact flat-cut bottom foot!
    cl = G.cubic_chain(
        (R - sd * 0.50, xh),
        [
            ((mx + 18.0, 62.0), (mx - 12.0, -55.0), (mx - 42.0, -148.0)),
            ((mx - 72.0, desc - ov + sh * 0.5), (mx - 115.0, desc - ov + sh * 0.5), (L + 16.0, desc - ov + sh * 0.5)),
        ],
    )
    sweep = G.stroke_aniso(cl, sd * 0.97, sh * 0.95, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.intersect(G.union_all([d1, sweep]), G.rect(L - 40.0, desc - ov - 20.0, R + 40.0, xh)), s)


def build_z(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    xh = s.x_height
    sh, sd = s.sh, s.sd * 0.95
    return _finish(G.intersect(G.union_all([
        G.rect(L, xh - sh, R, xh),
        G.rect(L, 0.0, R, sh),
        G.diag_bar(R - sd * 0.56, xh - sh * 0.35, L + sd * 0.56, sh * 0.35, sd, "horizontal"),
    ]), G.rect(L, 0.0, R, xh)), s)


# ---------------------------------------------------------------------------
# DIGITS 0 - 9 (Dotted zero DEFAULT; slashed zero via +zero / +ss01)
# ---------------------------------------------------------------------------

def build_zero(s: StyleConfig, slashed: bool = False) -> pathops.Path:
    L, R = s.left + 2.0, s.right - 2.0
    cap, ov = s.cap_height, s.overshoot
    ring = G.oval_ring(L, -ov, R, cap + ov, s.sv, s.sh, rx=148.0, ry=162.0, k=s.super_k)
    if slashed:
        slash = G.diag_bar(L + s.sv * 0.72, 118.0, R - s.sv * 0.72, cap - 118.0, s.hair, "perp")
        outer_clip = G.squircle(L, -ov, R, cap + ov, rx=148.0, ry=162.0, k=s.super_k)
        return _finish(G.union_all([ring, G.intersect(slash, outer_clip)]), s)
    # Default: Carbon Mono crisp square-cut dotted zero (capped so Bold keeps a clean open halo!)
    inner_w = (R - L) - 2.0 * s.sv
    dot_sz = min(s.sv * 1.42, inner_w * 0.56)
    center_dot = G.dot(s.mid_x, cap * 0.50, dot_sz)
    return _finish(G.union_all([ring, center_dot]), s)


def build_one(s: StyleConfig) -> pathops.Path:
    """Crisp industrial '1': flat-stepped top flag + vertical stem + full base serif."""
    mx = s.mid_x
    cap = s.cap_height
    sv, sh = s.sv, s.sh
    stem_l = mx - sv * 0.32
    vstem = G.rect(stem_l, 0.0, stem_l + sv, cap)
    base = G.rect(s.left + 32.0, 0.0, s.right - 28.0, sh)
    # Crisp flat-top beveled flag (Berkeley Mono / technical look)
    flag_x = s.left + 36.0
    flag = G.polygon([
        (stem_l, cap),
        (stem_l + sv * 0.2, cap),
        (stem_l + sv * 0.2, cap - sh * 1.15),
        (flag_x, cap - 148.0),
        (flag_x, cap - 148.0 + sh * 1.05),
    ])
    return _finish(G.union_all([vstem, base, flag]), s)


def build_two(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 6.0, s.right - 6.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_y = cap + ov - sh * 0.5
    xr = R - sv * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (xl + 4.0, cap - 178.0),
        [
            ((xl + 4.0, top_y - 4.0), (mx - 122.0, top_y), (mx, top_y)),
            ((mx + 124.0, top_y), (xr, top_y - 6.0), (xr, cap - 182.0)),
            ((xr, cap - 315.0), (mx + 18.0, 265.0), (L + sv * 0.46, sh * 0.50)),
        ],
    )
    curve = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    base = G.rect(L, 0.0, R, sh)
    return _finish(G.intersect(G.union_all([curve, base]), G.rect(L, 0.0, R + 20.0, cap + ov + 10.0)), s)


def build_three(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, thin = s.sv, s.sh, s.thin
    top_y = cap + ov - sh * 0.5
    bot_y = -ov + sh * 0.5
    mid_y = cap * 0.53
    xr_t = R - sv * 0.5 - 14.0
    xr_b = R - sv * 0.5
    xl = L + sv * 0.5

    cl_t = G.cubic_chain(
        (xl + 14.0, cap - 142.0),
        [
            ((xl + 20.0, top_y - 4.0), (mx - 112.0, top_y), (mx - 4.0, top_y)),
            ((mx + 116.0, top_y), (xr_t, top_y - 6.0), (xr_t, mid_y + 162.0)),
            ((xr_t, mid_y + 12.0), (mx + 112.0, mid_y), (mx - 22.0, mid_y)),
        ],
    )
    cl_b = G.cubic_chain(
        (mx - 22.0, mid_y),
        [
            ((mx + 126.0, mid_y), (xr_b, mid_y - 14.0), (xr_b, bot_y + 172.0)),
            ((xr_b, bot_y + 6.0), (mx + 126.0, bot_y), (mx - 2.0, bot_y)),
            ((mx - 122.0, bot_y), (xl, bot_y + 6.0), (xl, 158.0)),
        ],
    )
    p1 = G.stroke_aniso(cl_t, sv * 0.96, sh * 0.96, cap=pathops.LineCap.BUTT_CAP)
    p2 = G.stroke_aniso(cl_b, sv * 0.98, sh * 0.98, cap=pathops.LineCap.BUTT_CAP)
    waist = G.bar(mx - 24.0, mx + 44.0, mid_y, thin)
    return _finish(G.union_all([p1, p2, waist]), s)


def build_four(s: StyleConfig) -> pathops.Path:
    L, R = s.wide_bearing + 6.0, s.advance - (s.wide_bearing + 4.0)
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    stem_x = R - 98.0 - sv * 0.5
    bar_y = 215.0
    return _finish(G.intersect(G.union_all([
        G.rect(stem_x, 0.0, stem_x + sv, cap),
        G.rect(L, bar_y - sh * 0.5, R, bar_y + sh * 0.5),
        G.diag_bar(L + sd * 0.44, bar_y + sh * 0.15, stem_x + sv * 0.35, cap, sd * 0.96, "horizontal"),
    ]), G.rect(L, 0.0, R, cap)), s)


def build_five(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 10.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh = s.sv, s.sh
    top_bar = G.rect(L + 12.0, cap - sh, R - 14.0, cap)
    upper_stem = G.rect(L + 12.0, 368.0, L + 12.0 + sv * 0.94, cap)
    belly_top = 458.0
    bot_y = -ov + sh * 0.5
    xr = R - sv * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (L + 12.0 + sv * 0.45, 378.0),
        [
            ((L + 74.0, belly_top - sh * 0.5), (mx + 116.0, belly_top - sh * 0.5), (xr, belly_top - 135.0)),
            ((xr, bot_y + 8.0), (mx + 126.0, bot_y), (mx, bot_y)),
            ((mx - 122.0, bot_y), (xl, bot_y + 8.0), (xl, 162.0)),
        ],
    )
    belly = G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)
    return _finish(G.union_all([top_bar, upper_stem, belly]), s)


def build_six(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl = G.oval_ring(L, -ov, R, 448.0, sv, sh, rx=142.0, ry=138.0, k=k)
    top_y = cap + ov - sh * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (xl, 230.0),
        [
            ((xl, cap - 145.0), (xl + 16.0, top_y - 6.0), (mx + 20.0, top_y)),
            ((mx + 118.0, top_y), (R - sv * 0.5 - 10.0, top_y - 10.0), (R - sv * 0.5 - 10.0, cap - 112.0)),
        ],
    )
    return _finish(G.union_all([bowl, G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)]), s)


def build_seven(s: StyleConfig) -> pathops.Path:
    """Signature Carbon Mono technical '7': crisp top-left downward hook + razor-straight diagonal."""
    L, R = s.left + 6.0, s.right - 6.0
    cap = s.cap_height
    sv, sh, sd = s.sv, s.sh, s.sd
    top = G.rect(L, cap - sh, R, cap)
    # Crisp retro-technical top-left downward tick (Berkeley Mono / IBM Plex vibe)
    top_tick = G.rect(L, cap - 132.0, L + sv * 0.90, cap)
    leg = G.diag_bar(R - sd * 0.48, cap - sh * 0.25, L + 112.0, 0.0, sd * 1.02, "horizontal")
    return _finish(G.intersect(G.union_all([top, top_tick, leg]), G.rect(L, 0.0, R, cap)), s)


def build_eight(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    cap, ov = s.cap_height, s.overshoot
    sv, sh, thin, k = s.sv, s.sh, s.thin, s.super_k
    mid_y = cap * 0.525
    inset = 18.0
    upper = G.oval_ring(L + inset, mid_y - thin * 0.52, R - inset, cap + ov, sv * 0.96, sh * 0.94, rx=126.0, ry=118.0, k=k)
    lower = G.oval_ring(L, -ov, R, mid_y + thin * 0.52, sv, sh * 0.96, rx=142.0, ry=132.0, k=k)
    return _finish(G.union_all([upper, lower]), s)


def build_nine(s: StyleConfig) -> pathops.Path:
    L, R = s.left + 4.0, s.right - 4.0
    mx = s.mid_x
    cap, ov = s.cap_height, s.overshoot
    sv, sh, k = s.sv, s.sh, s.super_k
    bowl = G.oval_ring(L, -ov, R, 448.0, sv, sh, rx=142.0, ry=138.0, k=k)
    top_y = cap + ov - sh * 0.5
    xl = L + sv * 0.5
    cl = G.cubic_chain(
        (xl, 230.0),
        [
            ((xl, cap - 145.0), (xl + 16.0, top_y - 6.0), (mx + 20.0, top_y)),
            ((mx + 118.0, top_y), (R - sv * 0.5 - 10.0, top_y - 10.0), (R - sv * 0.5 - 10.0, cap - 112.0)),
        ],
    )
    six_upright = G.union_all([bowl, G.stroke_aniso(cl, sv, sh, cap=pathops.LineCap.BUTT_CAP)])
    return _finish(G.rotate(six_upright, 180.0, mx, cap * 0.5), s)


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
