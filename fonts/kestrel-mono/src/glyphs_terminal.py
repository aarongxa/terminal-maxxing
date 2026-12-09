"""Terminal & TUI glyphs for Kestrel Mono.

Covers:
- Complete Unicode Box Drawing block (U+2500 - U+257F, 128 glyphs)
- Complete Unicode Block Elements block (U+2580 - U+259F, 32 glyphs)
- Key Geometric Shapes (U+25A0 - U+25CF)
- Complete Unicode Braille Patterns (U+2800 - U+28FF, 256 glyphs for CLI spinners & btop graphs)
- Powerline Symbols (U+E0A0 - U+E0A2, U+E0B0 - U+E0BF: arrows, rounded pills, diagonal separators, git branch, lock)

All cell-filling glyphs align strictly to x in [0, 600] and y in [-250, 950]
(matching hhea/OS/2 vertical metrics) and are kept upright even in Italic styles
so terminal borders, tmux splits, and statuslines stay razor-straight and seamless.
"""

from __future__ import annotations
import math
import pathops
from .metrics import StyleConfig
from . import geom as G


# ---------------------------------------------------------------------------
# BOX DRAWING (U+2500 - U+257F)
# ---------------------------------------------------------------------------
# Arm codes: 0=none, 1=light, 2=heavy, 3=double
# Tuple order: (left, right, up, down)

_BOX_ARMS: dict[int, tuple[int, int, int, int]] = {
    0x2500: (1, 1, 0, 0), 0x2501: (2, 2, 0, 0), 0x2502: (0, 0, 1, 1), 0x2503: (0, 0, 2, 2),
    # Corners (down & right)
    0x250C: (0, 1, 0, 1), 0x250D: (0, 2, 0, 1), 0x250E: (0, 1, 0, 2), 0x250F: (0, 2, 0, 2),
    # Corners (down & left)
    0x2510: (1, 0, 0, 1), 0x2511: (2, 0, 0, 1), 0x2512: (1, 0, 0, 2), 0x2513: (2, 0, 0, 2),
    # Corners (up & right)
    0x2514: (0, 1, 1, 0), 0x2515: (0, 2, 1, 0), 0x2516: (0, 1, 2, 0), 0x2517: (0, 2, 2, 0),
    # Corners (up & left)
    0x2518: (1, 0, 1, 0), 0x2519: (2, 0, 1, 0), 0x251A: (1, 0, 2, 0), 0x251B: (2, 0, 2, 0),
    # Vertical & right
    0x251C: (0, 1, 1, 1), 0x251D: (0, 2, 1, 1), 0x251E: (0, 1, 2, 1), 0x251F: (0, 1, 1, 2),
    0x2520: (0, 1, 2, 2), 0x2521: (0, 2, 2, 1), 0x2522: (0, 2, 1, 2), 0x2523: (0, 2, 2, 2),
    # Vertical & left
    0x2524: (1, 0, 1, 1), 0x2525: (2, 0, 1, 1), 0x2526: (1, 0, 2, 1), 0x2527: (1, 0, 1, 2),
    0x2528: (1, 0, 2, 2), 0x2529: (2, 0, 2, 1), 0x252A: (2, 0, 1, 2), 0x252B: (2, 0, 2, 2),
    # Down & horizontal
    0x252C: (1, 1, 0, 1), 0x252D: (2, 1, 0, 1), 0x252E: (1, 2, 0, 1), 0x252F: (2, 2, 0, 1),
    0x2530: (1, 1, 0, 2), 0x2531: (2, 1, 0, 2), 0x2532: (1, 2, 0, 2), 0x2533: (2, 2, 0, 2),
    # Up & horizontal
    0x2534: (1, 1, 1, 0), 0x2535: (2, 1, 1, 0), 0x2536: (1, 2, 1, 0), 0x2537: (2, 2, 1, 0),
    0x2538: (1, 1, 2, 0), 0x2539: (2, 1, 2, 0), 0x253A: (1, 2, 2, 0), 0x253B: (2, 2, 2, 0),
    # Crosses
    0x253C: (1, 1, 1, 1), 0x253D: (2, 1, 1, 1), 0x253E: (1, 2, 1, 1), 0x253F: (2, 2, 1, 1),
    0x2540: (1, 1, 2, 1), 0x2541: (1, 1, 1, 2), 0x2542: (1, 1, 2, 2), 0x2543: (2, 1, 2, 1),
    0x2544: (1, 2, 2, 1), 0x2545: (2, 1, 1, 2), 0x2546: (1, 2, 1, 2), 0x2547: (2, 2, 2, 1),
    0x2548: (2, 2, 1, 2), 0x2549: (2, 1, 2, 2), 0x254A: (1, 2, 2, 2), 0x254B: (2, 2, 2, 2),
    # Double & single-double mixes
    0x2550: (3, 3, 0, 0), 0x2551: (0, 0, 3, 3),
    0x2552: (0, 3, 0, 1), 0x2553: (0, 1, 0, 3), 0x2554: (0, 3, 0, 3),
    0x2555: (3, 0, 0, 1), 0x2556: (1, 0, 0, 3), 0x2557: (3, 0, 0, 3),
    0x2558: (0, 3, 1, 0), 0x2559: (0, 1, 3, 0), 0x255A: (0, 3, 3, 0),
    0x255B: (3, 0, 1, 0), 0x255C: (1, 0, 3, 0), 0x255D: (3, 0, 3, 0),
    0x255E: (0, 3, 1, 1), 0x255F: (0, 1, 3, 3), 0x2560: (0, 3, 3, 3),
    0x2561: (3, 0, 1, 1), 0x2562: (1, 0, 3, 3), 0x2563: (3, 0, 3, 3),
    0x2564: (3, 3, 0, 1), 0x2565: (1, 1, 0, 3), 0x2566: (3, 3, 0, 3),
    0x2567: (3, 3, 1, 0), 0x2568: (1, 1, 3, 0), 0x2569: (3, 3, 3, 0),
    0x256A: (3, 3, 1, 1), 0x256B: (1, 1, 3, 3), 0x256C: (3, 3, 3, 3),
    # Half lines
    0x2574: (1, 0, 0, 0), 0x2575: (0, 0, 1, 0), 0x2576: (0, 1, 0, 0), 0x2577: (0, 0, 0, 1),
    0x2578: (2, 0, 0, 0), 0x2579: (0, 0, 2, 0), 0x257A: (0, 2, 0, 0), 0x257B: (0, 0, 0, 2),
    0x257C: (1, 2, 0, 0), 0x257D: (0, 0, 1, 2), 0x257E: (2, 1, 0, 0), 0x257F: (0, 0, 2, 1),
}


def _build_box_from_arms(arms: tuple[int, int, int, int], s: StyleConfig) -> pathops.Path:
    left, right, up, down = arms
    W = float(s.advance)
    cx = W * 0.5
    y0, y1 = s.cell_bottom, s.cell_top
    cy = s.cell_mid_y
    tl = s.box_light
    th = s.box_heavy
    td = max(tl * 0.68, 42.0)  # Thickness of each parallel line in a double stroke
    dg = max(tl * 0.92, 62.0)  # Half-spacing of double stroke centers from cx/cy

    def w_of(code: int) -> float:
        return tl if code == 1 else (th if code == 2 else 0.0)

    parts: list[pathops.Path] = []

    # Determine bounding junction extent at center so single/heavy arms meet flush
    has_h_dbl = (left == 3 or right == 3)
    has_v_dbl = (up == 3 or down == 3)
    cx_w = max(w_of(up), w_of(down), (2.0 * dg + td) if has_v_dbl else 0.0, w_of(left), w_of(right))
    cy_h = max(w_of(left), w_of(right), (2.0 * dg + td) if has_h_dbl else 0.0, w_of(up), w_of(down))

    # Helper for single/heavy horizontal arms
    if left in (1, 2):
        w = w_of(left)
        x_end = (cx - dg + td * 0.5) if (has_v_dbl and right == 0) else (cx + max(w_of(up), w_of(down), w) * 0.5)
        parts.append(G.bar(0.0, x_end, cy, w))
    if right in (1, 2):
        w = w_of(right)
        x_start = (cx + dg - td * 0.5) if (has_v_dbl and left == 0) else (cx - max(w_of(up), w_of(down), w) * 0.5)
        parts.append(G.bar(x_start, W, cy, w))
    if up in (1, 2):
        w = w_of(up)
        y_start = (cy + dg - td * 0.5) if (has_h_dbl and down == 0) else (cy - max(w_of(left), w_of(right), w) * 0.5)
        parts.append(G.stem(cx, y_start, y1, w))
    if down in (1, 2):
        w = w_of(down)
        y_end = (cy - dg + td * 0.5) if (has_h_dbl and up == 0) else (cy + max(w_of(left), w_of(right), w) * 0.5)
        parts.append(G.stem(cx, y0, y_end, w))

    # Double horizontal arms (proper mitered inner/outer rails!)
    if left == 3:
        # Upper rail stops at inner vertical rail if up exists, outer rail if not
        x_top = (cx - dg + td * 0.5) if up == 3 else ((cx + dg + td * 0.5) if (down == 3 and right == 0) else (cx + max(w_of(up), w_of(down), td) * 0.5))
        x_bot = (cx - dg + td * 0.5) if down == 3 else ((cx + dg + td * 0.5) if (up == 3 and right == 0) else (cx + max(w_of(up), w_of(down), td) * 0.5))
        if right == 3:
            x_top = (cx - dg + td * 0.5) if up == 3 else cx
            x_bot = (cx - dg + td * 0.5) if down == 3 else cx
        parts.append(G.bar(0.0, x_top, cy + dg, td))
        parts.append(G.bar(0.0, x_bot, cy - dg, td))
    if right == 3:
        x_top = (cx + dg - td * 0.5) if up == 3 else ((cx - dg - td * 0.5) if (down == 3 and left == 0) else (cx - max(w_of(up), w_of(down), td) * 0.5))
        x_bot = (cx + dg - td * 0.5) if down == 3 else ((cx - dg - td * 0.5) if (up == 3 and left == 0) else (cx - max(w_of(up), w_of(down), td) * 0.5))
        if left == 3:
            x_top = (cx + dg - td * 0.5) if up == 3 else cx
            x_bot = (cx + dg - td * 0.5) if down == 3 else cx
        parts.append(G.bar(x_top, W, cy + dg, td))
        parts.append(G.bar(x_bot, W, cy - dg, td))

    # Double vertical arms
    if up == 3:
        y_l = (cy + dg - td * 0.5) if left == 3 else ((cy - dg - td * 0.5) if (right == 3 and down == 0) else (cy - max(w_of(left), w_of(right), td) * 0.5))
        y_r = (cy + dg - td * 0.5) if right == 3 else ((cy - dg - td * 0.5) if (left == 3 and down == 0) else (cy - max(w_of(left), w_of(right), td) * 0.5))
        if down == 3:
            y_l = (cy + dg - td * 0.5) if left == 3 else cy
            y_r = (cy + dg - td * 0.5) if right == 3 else cy
        parts.append(G.stem(cx - dg, y_l, y1, td))
        parts.append(G.stem(cx + dg, y_r, y1, td))
    if down == 3:
        y_l = (cy - dg + td * 0.5) if left == 3 else ((cy + dg + td * 0.5) if (right == 3 and up == 0) else (cy + max(w_of(left), w_of(right), td) * 0.5))
        y_r = (cy - dg + td * 0.5) if right == 3 else ((cy + dg + td * 0.5) if (left == 3 and up == 0) else (cy + max(w_of(left), w_of(right), td) * 0.5))
        if up == 3:
            y_l = (cy - dg + td * 0.5) if left == 3 else cy
            y_r = (cy - dg + td * 0.5) if right == 3 else cy
        parts.append(G.stem(cx - dg, y0, y_l, td))
        parts.append(G.stem(cx + dg, y0, y_r, td))

    return G.union_all(parts)


def _build_dashed_box(horizontal: bool, dashes: int, heavy: bool, s: StyleConfig) -> pathops.Path:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    cx, cy = W * 0.5, s.cell_mid_y
    t = s.box_heavy if heavy else s.box_light
    parts = []
    if horizontal:
        step = W / dashes
        dash_w = step * 0.62
        pad = (step - dash_w) * 0.5
        for i in range(dashes):
            parts.append(G.bar(i * step + pad, i * step + pad + dash_w, cy, t))
    else:
        H = y1 - y0
        step = H / dashes
        dash_h = step * 0.62
        pad = (step - dash_h) * 0.5
        for i in range(dashes):
            parts.append(G.stem(cx, y0 + i * step + pad, y0 + i * step + pad + dash_h, t))
    return G.union_all(parts)


def _build_rounded_corner(corner: str, s: StyleConfig) -> pathops.Path:
    """Rounded TUI corners ╭ ╮ ╯ ╰ (U+256D - U+2570)."""
    W = float(s.advance)
    cx, cy = W * 0.5, s.cell_mid_y
    y0, y1 = s.cell_bottom, s.cell_top
    r = 250.0  # Generous crisp terminal arc radius
    k = 0.55228475
    t = s.box_light

    if corner == "dr":  # ╭ down & right
        cl = pathops.Path()
        cl.moveTo(W, cy)
        cl.lineTo(cx + r, cy)
        cl.cubicTo(cx + r * (1 - k), cy, cx, cy - r * (1 - k), cx, cy - r)
        cl.lineTo(cx, y0)
    elif corner == "dl":  # ╮ down & left
        cl = pathops.Path()
        cl.moveTo(0.0, cy)
        cl.lineTo(cx - r, cy)
        cl.cubicTo(cx - r * (1 - k), cy, cx, cy - r * (1 - k), cx, cy - r)
        cl.lineTo(cx, y0)
    elif corner == "ul":  # ╯ up & left
        cl = pathops.Path()
        cl.moveTo(0.0, cy)
        cl.lineTo(cx - r, cy)
        cl.cubicTo(cx - r * (1 - k), cy, cx, cy + r * (1 - k), cx, cy + r)
        cl.lineTo(cx, y1)
    else:  # ╰ up & right
        cl = pathops.Path()
        cl.moveTo(W, cy)
        cl.lineTo(cx + r, cy)
        cl.cubicTo(cx + r * (1 - k), cy, cx, cy + r * (1 - k), cx, cy + r)
        cl.lineTo(cx, y1)
    return G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP)


def _build_shade(density: str, s: StyleConfig) -> pathops.Path:
    """Crisp tiled stipple patterns for ░ (U+2591), ▒ (U+2592), ▓ (U+2593)."""
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    H = y1 - y0
    cols, rows = 6, 12
    cw, ch = W / cols, H / rows
    parts = []
    if density == "light":  # 25%
        for r in range(rows):
            for c in range(cols):
                if (r + c) % 2 == 0 and r % 2 == 0:
                    parts.append(G.rect(c * cw + 14.0, y0 + r * ch + 14.0, (c + 1) * cw - 14.0, y0 + (r + 1) * ch - 14.0))
    elif density == "medium":  # 50% checkerboard
        for r in range(rows):
            for c in range(cols):
                if (r + c) % 2 == 0:
                    parts.append(G.rect(c * cw, y0 + r * ch, (c + 1) * cw, y0 + (r + 1) * ch))
    else:  # dark 75% (solid minus 25% holes)
        full = G.rect(0.0, y0, W, y1)
        holes = []
        for r in range(rows):
            for c in range(cols):
                if (r + c) % 2 == 1 and r % 2 == 1:
                    holes.append(G.rect(c * cw + 14.0, y0 + r * ch + 14.0, (c + 1) * cw - 14.0, y0 + (r + 1) * ch - 14.0))
        return G.diff(full, G.union_all(holes))
    return G.union_all(parts)


# ---------------------------------------------------------------------------
# POWERLINE SYMBOLS (U+E0A0 - U+E0BF)
# ---------------------------------------------------------------------------

def _build_powerline(s: StyleConfig) -> dict[int, pathops.Path]:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    cy = s.cell_mid_y
    t = s.box_light * 0.95
    pl: dict[int, pathops.Path] = {}

    # E0A0: Git branch icon 
    bx1, bx2 = 175.0, 435.0
    stem_main = G.stem(bx1, 40.0, 660.0, s.sv * 0.80)
    node_bot = G.oval_ring(bx1 - 95.0, -40.0, bx1 + 95.0, 150.0, s.sv * 0.72, s.sh * 0.72, rx=95.0, ry=95.0)
    node_top = G.oval_ring(bx1 - 95.0, 560.0, bx1 + 95.0, 750.0, s.sv * 0.72, s.sh * 0.72, rx=95.0, ry=95.0)
    node_br = G.oval_ring(bx2 - 95.0, 400.0, bx2 + 95.0, 590.0, s.sv * 0.72, s.sh * 0.72, rx=95.0, ry=95.0)
    curve_br = G.cubic_chain(
        (bx1, 160.0),
        [((bx1, 315.0), (bx2, 260.0), (bx2, 415.0))],
    )
    branch_arm = G.stroke_mono(curve_br, s.sv * 0.78)
    pl[0xE0A0] = G.union_all([stem_main, branch_arm, node_bot, node_top, node_br])

    # E0A2: Padlock (read-only) 
    body = G.squircle(105.0, 10.0, 495.0, 395.0, rx=52.0, ry=52.0)
    keyhole = G.union_all([G.circle(300.0, 235.0, 50.0), G.stem(300.0, 115.0, 235.0, 42.0)])
    shackle_o = G.squircle(175.0, 360.0, 425.0, 710.0, rx=125.0, ry=125.0, r_bl=(0, 0), r_br=(0, 0))
    shackle_i = G.squircle(175.0 + 58.0, 340.0, 425.0 - 58.0, 710.0 - 58.0, rx=67.0, ry=67.0, r_bl=(0, 0), r_br=(0, 0))
    pl[0xE0A2] = G.union_all([G.diff(body, keyhole), G.diff(shackle_o, shackle_i)])

    # E0B0: Solid right-pointing Powerline arrow 
    pl[0xE0B0] = G.polygon([(-2.0, y1), (W, cy), (-2.0, y0)])

    # E0B1: Thin right-pointing Powerline chevron 
    cl_r = G.polyline([(0.0, y1), (W - t * 0.5, cy), (0.0, y0)])
    pl[0xE0B1] = G.intersect(
        G.stroke_mono(cl_r, t, cap=pathops.LineCap.SQUARE_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0),
        G.rect(0.0, y0, W, y1),
    )

    # E0B2: Solid left-pointing Powerline arrow 
    pl[0xE0B2] = G.polygon([(W + 2.0, y1), (0.0, cy), (W + 2.0, y0)])

    # E0B3: Thin left-pointing Powerline chevron 
    cl_l = G.polyline([(W, y1), (t * 0.5, cy), (W, y0)])
    pl[0xE0B3] = G.intersect(
        G.stroke_mono(cl_l, t, cap=pathops.LineCap.SQUARE_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0),
        G.rect(0.0, y0, W, y1),
    )

    # E0B4: Solid right-pointing rounded half-pill 
    k = 0.55228475
    r_y = (y1 - y0) * 0.5
    pill_r = pathops.Path()
    pill_r.moveTo(-2.0, y0)
    pill_r.cubicTo(W * k, y0, W, cy - r_y * k, W, cy)
    pill_r.cubicTo(W, cy + r_y * k, W * k, y1, -2.0, y1)
    pill_r.close()
    pl[0xE0B4] = pill_r

    # E0B5: Thin right-pointing rounded arc 
    arc_r = pathops.Path()
    arc_r.moveTo(0.0, y0 + t * 0.5)
    arc_r.cubicTo((W - t * 0.5) * k, y0 + t * 0.5, W - t * 0.5, cy - r_y * k, W - t * 0.5, cy)
    arc_r.cubicTo(W - t * 0.5, cy + r_y * k, (W - t * 0.5) * k, y1 - t * 0.5, 0.0, y1 - t * 0.5)
    pl[0xE0B5] = G.intersect(G.stroke_mono(arc_r, t), G.rect(0.0, y0, W, y1))

    # E0B6: Solid left-pointing rounded half-pill 
    pill_l = G.mirror_x(pill_r, W * 0.5)
    pl[0xE0B6] = pill_l

    # E0B7: Thin left-pointing rounded arc 
    pl[0xE0B7] = G.mirror_x(pl[0xE0B5], W * 0.5)

    # E0B8 - E0BF: Diagonal Powerline triangles & slashes
    pl[0xE0B8] = G.polygon([(-2.0, y0), (W, y0), (-2.0, y1)])
    pl[0xE0B9] = G.intersect(G.diag_bar(0.0, y1, W, y0, t, "perp"), G.rect(0.0, y0, W, y1))
    pl[0xE0BA] = G.polygon([(0.0, y0), (W + 2.0, y0), (W + 2.0, y1)])
    pl[0xE0BB] = G.intersect(G.diag_bar(0.0, y0, W, y1, t, "perp"), G.rect(0.0, y0, W, y1))
    pl[0xE0BC] = G.polygon([(-2.0, y1), (W, y1), (-2.0, y0)])
    pl[0xE0BD] = G.intersect(G.diag_bar(0.0, y0, W, y1, t, "perp"), G.rect(0.0, y0, W, y1))
    pl[0xE0BE] = G.polygon([(0.0, y1), (W + 2.0, y1), (W + 2.0, y0)])
    pl[0xE0BF] = G.intersect(G.diag_bar(0.0, y1, W, y0, t, "perp"), G.rect(0.0, y0, W, y1))

    return pl


# ---------------------------------------------------------------------------
# BUILD ALL TERMINAL GLYPHS (returns codepoint -> pathops.Path)
# ---------------------------------------------------------------------------

def build_all_terminal(s: StyleConfig) -> dict[int, pathops.Path]:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    H = y1 - y0
    cx, cy = W * 0.5, s.cell_mid_y
    glyphs: dict[int, pathops.Path] = {}

    # 1. Box Drawing (U+2500 - U+257F)
    for cp, arms in _BOX_ARMS.items():
        glyphs[cp] = _build_box_from_arms(arms, s)

    # Dashed box lines
    glyphs[0x2504] = _build_dashed_box(True, 3, False, s)
    glyphs[0x2505] = _build_dashed_box(True, 3, True, s)
    glyphs[0x2506] = _build_dashed_box(False, 3, False, s)
    glyphs[0x2507] = _build_dashed_box(False, 3, True, s)
    glyphs[0x2508] = _build_dashed_box(True, 4, False, s)
    glyphs[0x2509] = _build_dashed_box(True, 4, True, s)
    glyphs[0x250A] = _build_dashed_box(False, 4, False, s)
    glyphs[0x250B] = _build_dashed_box(False, 4, True, s)
    glyphs[0x254C] = _build_dashed_box(True, 2, False, s)
    glyphs[0x254D] = _build_dashed_box(True, 2, True, s)
    glyphs[0x254E] = _build_dashed_box(False, 2, False, s)
    glyphs[0x254F] = _build_dashed_box(False, 2, True, s)

    # Rounded corners ╭ ╮ ╯ ╰
    glyphs[0x256D] = _build_rounded_corner("dr", s)
    glyphs[0x256E] = _build_rounded_corner("dl", s)
    glyphs[0x256F] = _build_rounded_corner("ul", s)
    glyphs[0x2570] = _build_rounded_corner("ur", s)

    # Diagonals ╱ ╲ ╳
    d_up = G.intersect(G.diag_bar(0.0, y0, W, y1, s.box_light, "perp"), G.rect(0.0, y0, W, y1))
    d_dn = G.intersect(G.diag_bar(0.0, y1, W, y0, s.box_light, "perp"), G.rect(0.0, y0, W, y1))
    glyphs[0x2571] = d_up
    glyphs[0x2572] = d_dn
    glyphs[0x2573] = G.union_all([d_up, d_dn])

    # 2. Block Elements (U+2580 - U+259F)
    glyphs[0x2580] = G.rect(0.0, cy, W, y1)                       # ▀ upper half
    for i in range(1, 9):
        glyphs[0x2580 + i] = G.rect(0.0, y0, W, y0 + H * (i / 8.0))  # ▁..█ lower 1/8..8/8
    for i in range(1, 8):
        glyphs[0x2588 + i] = G.rect(0.0, y0, W * ((8 - i) / 8.0), y1)  # ▉..▏ left 7/8..1/8
    glyphs[0x2590] = G.rect(cx, y0, W, y1)                        # ▐ right half
    glyphs[0x2591] = _build_shade("light", s)                     # ░
    glyphs[0x2592] = _build_shade("medium", s)                    # ▒
    glyphs[0x2593] = _build_shade("dark", s)                      # ▓
    glyphs[0x2594] = G.rect(0.0, y1 - H / 8.0, W, y1)             # ▔ upper 1/8
    glyphs[0x2595] = G.rect(W * 7.0 / 8.0, y0, W, y1)             # ▕ right 1/8

    # Quadrants (U+2596 - U+259F): bitmask BL=1, BR=2, TL=4, TR=8
    quad_masks = {
        0x2596: 0b0001, 0x2597: 0b0010, 0x2598: 0b0100, 0x2599: 0b0111, 0x259A: 0b0110,
        0x259B: 0b1101, 0x259C: 0b1110, 0x259D: 0b1000, 0x259E: 0b1001, 0x259F: 0b1011,
    }
    q_rects = {
        0b0001: G.rect(0.0, y0, cx, cy),
        0b0010: G.rect(cx, y0, W, cy),
        0b0100: G.rect(0.0, cy, cx, y1),
        0b1000: G.rect(cx, cy, W, y1),
    }
    for cp, mask in quad_masks.items():
        glyphs[cp] = G.union_all([r for bit, r in q_rects.items() if mask & bit])

    # 3. Geometric Shapes (commonly used in TUIs & CLI prompts)
    t_geo = s.sh * 0.92
    sq_r = 215.0
    glyphs[0x25A0] = G.rect(cx - sq_r, cy - sq_r, cx + sq_r, cy + sq_r)  # ■
    glyphs[0x25A1] = G.diff(G.rect(cx - sq_r, cy - sq_r, cx + sq_r, cy + sq_r), G.rect(cx - sq_r + t_geo, cy - sq_r + t_geo, cx + sq_r - t_geo, cy + sq_r - t_geo))  # □
    glyphs[0x25AA] = G.rect(cx - 120.0, cy - 120.0, cx + 120.0, cy + 120.0)  # ▪
    glyphs[0x25AB] = G.diff(G.rect(cx - 120.0, cy - 120.0, cx + 120.0, cy + 120.0), G.rect(cx - 120.0 + t_geo * 0.7, cy - 120.0 + t_geo * 0.7, cx + 120.0 - t_geo * 0.7, cy + 120.0 - t_geo * 0.7))  # ▫
    # Triangles ▲ △ ▶ ▷ ▼ ▽ ◀ ◁
    tri_u = G.polygon([(cx, cy + 220.0), (cx + 225.0, cy - 175.0), (cx - 225.0, cy - 175.0)])
    tri_d = G.polygon([(cx, cy - 220.0), (cx + 225.0, cy + 175.0), (cx - 225.0, cy + 175.0)])
    tri_r = G.polygon([(cx + 215.0, cy), (cx - 175.0, cy + 215.0), (cx - 175.0, cy - 215.0)])
    tri_l = G.polygon([(cx - 215.0, cy), (cx + 175.0, cy + 215.0), (cx + 175.0, cy - 215.0)])
    glyphs[0x25B2] = tri_u
    glyphs[0x25B3] = G.stroke_mono(tri_u, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25B6] = tri_r
    glyphs[0x25B7] = G.stroke_mono(tri_r, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25B8] = G.scale(tri_r, 0.72, 0.72, cx, cy)  # ▸ small right triangle
    glyphs[0x25BC] = tri_d
    glyphs[0x25BD] = G.stroke_mono(tri_d, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25BE] = G.scale(tri_d, 0.72, 0.72, cx, cy)  # ▾ small down triangle
    glyphs[0x25C0] = tri_l
    glyphs[0x25C1] = G.stroke_mono(tri_l, t_geo, join=pathops.LineJoin.MITER_JOIN)
    # Diamonds ◆ ◇ & Circles ○ ● ◉
    dia = G.polygon([(cx, cy + 235.0), (cx + 235.0, cy), (cx, cy - 235.0), (cx - 235.0, cy)])
    glyphs[0x25C6] = dia
    glyphs[0x25C7] = G.stroke_mono(dia, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25CB] = G.oval_ring(cx - 220.0, cy - 220.0, cx + 220.0, cy + 220.0, t_geo, t_geo, rx=220.0, ry=220.0, k=0.5523)  # ○
    glyphs[0x25CF] = G.circle(cx, cy, 220.0)  # ●
    glyphs[0x25C9] = G.union_all([glyphs[0x25CB], G.circle(cx, cy, 102.0)])  # ◉

    # 4. Complete Braille Patterns (U+2800 - U+28FF) for CLI spinners & btop graphs
    # Dot positions: (bit_index -> (col 0..1, row 0..3 top-to-bottom))
    braille_bits = [
        (0, 0), (0, 1), (0, 2), (1, 0),
        (1, 1), (1, 2), (0, 3), (1, 3),
    ]
    bx_cols = [175.0, 425.0]
    by_rows = [710.0, 480.0, 250.0, 20.0]
    dot_d = max(s.sv * 1.48, 120.0)
    for mask in range(256):
        if mask == 0:
            glyphs[0x2800] = G.new_path()
            continue
        dots = []
        for bit, (col, row) in enumerate(braille_bits):
            if mask & (1 << bit):
                dots.append(G.dot(bx_cols[col], by_rows[row], dot_d))
        glyphs[0x2800 + mask] = G.union_all(dots)

    # 5. Powerline symbols
    glyphs.update(_build_powerline(s))

    return glyphs
