"""Terminal & TUI glyphs for Carbon Mono (cell-locked to 540 x 1200).

Complete Unicode Box Drawing (U+2500-257F), Block Elements (U+2580-259F),
Geometric Shapes, Braille Patterns (U+2800-28FF), and Powerline symbols
(U+E0A0, U+E0A2, U+E0B0-E0BF). Always upright even in Italic styles.
"""

from __future__ import annotations
import pathops
from .metrics import StyleConfig
from . import geom as G

_BOX_ARMS: dict[int, tuple[int, int, int, int]] = {
    0x2500: (1, 1, 0, 0), 0x2501: (2, 2, 0, 0), 0x2502: (0, 0, 1, 1), 0x2503: (0, 0, 2, 2),
    0x250C: (0, 1, 0, 1), 0x250D: (0, 2, 0, 1), 0x250E: (0, 1, 0, 2), 0x250F: (0, 2, 0, 2),
    0x2510: (1, 0, 0, 1), 0x2511: (2, 0, 0, 1), 0x2512: (1, 0, 0, 2), 0x2513: (2, 0, 0, 2),
    0x2514: (0, 1, 1, 0), 0x2515: (0, 2, 1, 0), 0x2516: (0, 1, 2, 0), 0x2517: (0, 2, 2, 0),
    0x2518: (1, 0, 1, 0), 0x2519: (2, 0, 1, 0), 0x251A: (1, 0, 2, 0), 0x251B: (2, 0, 2, 0),
    0x251C: (0, 1, 1, 1), 0x251D: (0, 2, 1, 1), 0x251E: (0, 1, 2, 1), 0x251F: (0, 1, 1, 2),
    0x2520: (0, 1, 2, 2), 0x2521: (0, 2, 2, 1), 0x2522: (0, 2, 1, 2), 0x2523: (0, 2, 2, 2),
    0x2524: (1, 0, 1, 1), 0x2525: (2, 0, 1, 1), 0x2526: (1, 0, 2, 1), 0x2527: (1, 0, 1, 2),
    0x2528: (1, 0, 2, 2), 0x2529: (2, 0, 2, 1), 0x252A: (2, 0, 1, 2), 0x252B: (2, 0, 2, 2),
    0x252C: (1, 1, 0, 1), 0x252D: (2, 1, 0, 1), 0x252E: (1, 2, 0, 1), 0x252F: (2, 2, 0, 1),
    0x2530: (1, 1, 0, 2), 0x2531: (2, 1, 0, 2), 0x2532: (1, 2, 0, 2), 0x2533: (2, 2, 0, 2),
    0x2534: (1, 1, 1, 0), 0x2535: (2, 1, 1, 0), 0x2536: (1, 2, 1, 0), 0x2537: (2, 2, 1, 0),
    0x2538: (1, 1, 2, 0), 0x2539: (2, 1, 2, 0), 0x253A: (1, 2, 2, 0), 0x253B: (2, 2, 2, 0),
    0x253C: (1, 1, 1, 1), 0x253D: (2, 1, 1, 1), 0x253E: (1, 2, 1, 1), 0x253F: (2, 2, 1, 1),
    0x2540: (1, 1, 2, 1), 0x2541: (1, 1, 1, 2), 0x2542: (1, 1, 2, 2), 0x2543: (2, 1, 2, 1),
    0x2544: (1, 2, 2, 1), 0x2545: (2, 1, 1, 2), 0x2546: (1, 2, 1, 2), 0x2547: (2, 2, 2, 1),
    0x2548: (2, 2, 1, 2), 0x2549: (2, 1, 2, 2), 0x254A: (1, 2, 2, 2), 0x254B: (2, 2, 2, 2),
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
    tl, th = s.box_light, s.box_heavy
    td = max(tl * 0.68, 40.0)
    dg = max(tl * 0.90, 56.0)

    def w_of(code: int) -> float:
        return tl if code == 1 else (th if code == 2 else 0.0)

    parts: list[pathops.Path] = []
    has_h_dbl = (left == 3 or right == 3)
    has_v_dbl = (up == 3 or down == 3)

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

    if left == 3:
        x_top = (cx - dg + td * 0.5) if up == 3 else ((cx + dg + td * 0.5) if (down == 3 and right == 0) else (cx + max(w_of(up), w_of(down), td) * 0.5))
        x_bot = (cx - dg + td * 0.5) if down == 3 else ((cx + dg + td * 0.5) if (up == 3 and right == 0) else (cx + max(w_of(up), w_of(down), td) * 0.5))
        if right == 3:
            x_top = (cx - dg + td * 0.5) if up == 3 else cx
            x_bot = (cx - dg + td * 0.5) if down == 3 else cx
        parts.extend([G.bar(0.0, x_top, cy + dg, td), G.bar(0.0, x_bot, cy - dg, td)])
    if right == 3:
        x_top = (cx + dg - td * 0.5) if up == 3 else ((cx - dg - td * 0.5) if (down == 3 and left == 0) else (cx - max(w_of(up), w_of(down), td) * 0.5))
        x_bot = (cx + dg - td * 0.5) if down == 3 else ((cx - dg - td * 0.5) if (up == 3 and left == 0) else (cx - max(w_of(up), w_of(down), td) * 0.5))
        if left == 3:
            x_top = (cx + dg - td * 0.5) if up == 3 else cx
            x_bot = (cx + dg - td * 0.5) if down == 3 else cx
        parts.extend([G.bar(x_top, W, cy + dg, td), G.bar(x_bot, W, cy - dg, td)])

    if up == 3:
        y_l = (cy + dg - td * 0.5) if left == 3 else ((cy - dg - td * 0.5) if (right == 3 and down == 0) else (cy - max(w_of(left), w_of(right), td) * 0.5))
        y_r = (cy + dg - td * 0.5) if right == 3 else ((cy - dg - td * 0.5) if (left == 3 and down == 0) else (cy - max(w_of(left), w_of(right), td) * 0.5))
        if down == 3:
            y_l = (cy + dg - td * 0.5) if left == 3 else cy
            y_r = (cy + dg - td * 0.5) if right == 3 else cy
        parts.extend([G.stem(cx - dg, y_l, y1, td), G.stem(cx + dg, y_r, y1, td)])
    if down == 3:
        y_l = (cy - dg + td * 0.5) if left == 3 else ((cy + dg + td * 0.5) if (right == 3 and up == 0) else (cy + max(w_of(left), w_of(right), td) * 0.5))
        y_r = (cy - dg + td * 0.5) if right == 3 else ((cy + dg + td * 0.5) if (left == 3 and up == 0) else (cy + max(w_of(left), w_of(right), td) * 0.5))
        if up == 3:
            y_l = (cy - dg + td * 0.5) if left == 3 else cy
            y_r = (cy - dg + td * 0.5) if right == 3 else cy
        parts.extend([G.stem(cx - dg, y0, y_l, td), G.stem(cx + dg, y0, y_r, td)])

    return G.union_all(parts)


def _build_dashed_box(horizontal: bool, dashes: int, heavy: bool, s: StyleConfig) -> pathops.Path:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    cx, cy = W * 0.5, s.cell_mid_y
    t = s.box_heavy if heavy else s.box_light
    parts = []
    if horizontal:
        step = W / dashes
        dw = step * 0.62
        pad = (step - dw) * 0.5
        for i in range(dashes):
            parts.append(G.bar(i * step + pad, i * step + pad + dw, cy, t))
    else:
        H = y1 - y0
        step = H / dashes
        dh = step * 0.62
        pad = (step - dh) * 0.5
        for i in range(dashes):
            parts.append(G.stem(cx, y0 + i * step + pad, y0 + i * step + pad + dh, t))
    return G.union_all(parts)


def _build_rounded_corner(corner: str, s: StyleConfig) -> pathops.Path:
    W = float(s.advance)
    cx, cy = W * 0.5, s.cell_mid_y
    y0, y1 = s.cell_bottom, s.cell_top
    r = 215.0
    k = 0.55228475
    t = s.box_light
    cl = pathops.Path()
    if corner == "dr":
        cl.moveTo(W, cy); cl.lineTo(cx + r, cy); cl.cubicTo(cx + r * (1 - k), cy, cx, cy - r * (1 - k), cx, cy - r); cl.lineTo(cx, y0)
    elif corner == "dl":
        cl.moveTo(0.0, cy); cl.lineTo(cx - r, cy); cl.cubicTo(cx - r * (1 - k), cy, cx, cy - r * (1 - k), cx, cy - r); cl.lineTo(cx, y0)
    elif corner == "ul":
        cl.moveTo(0.0, cy); cl.lineTo(cx - r, cy); cl.cubicTo(cx - r * (1 - k), cy, cx, cy + r * (1 - k), cx, cy + r); cl.lineTo(cx, y1)
    else:
        cl.moveTo(W, cy); cl.lineTo(cx + r, cy); cl.cubicTo(cx + r * (1 - k), cy, cx, cy + r * (1 - k), cx, cy + r); cl.lineTo(cx, y1)
    return G.stroke_mono(cl, t, cap=pathops.LineCap.BUTT_CAP)


def _build_shade(density: str, s: StyleConfig) -> pathops.Path:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    H = y1 - y0
    cols, rows = 6, 12
    cw, ch = W / cols, H / rows
    parts = []
    if density == "light":
        for r in range(rows):
            for c in range(cols):
                if (r + c) % 2 == 0 and r % 2 == 0:
                    parts.append(G.rect(c * cw + 12.0, y0 + r * ch + 12.0, (c + 1) * cw - 12.0, y0 + (r + 1) * ch - 12.0))
    elif density == "medium":
        for r in range(rows):
            for c in range(cols):
                if (r + c) % 2 == 0:
                    parts.append(G.rect(c * cw, y0 + r * ch, (c + 1) * cw, y0 + (r + 1) * ch))
    else:
        full = G.rect(0.0, y0, W, y1)
        holes = [
            G.rect(c * cw + 12.0, y0 + r * ch + 12.0, (c + 1) * cw - 12.0, y0 + (r + 1) * ch - 12.0)
            for r in range(rows) for c in range(cols) if (r + c) % 2 == 1 and r % 2 == 1
        ]
        return G.diff(full, G.union_all(holes))
    return G.union_all(parts)


def _build_powerline(s: StyleConfig) -> dict[int, pathops.Path]:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    cy = s.cell_mid_y
    t = s.box_light * 0.95
    pl: dict[int, pathops.Path] = {}

    # E0A0: Git branch icon
    bx1, bx2 = 158.0, 392.0
    stem_main = G.stem(bx1, 40.0, 660.0, s.sv * 0.80)
    node_bot = G.oval_ring(bx1 - 88.0, -35.0, bx1 + 88.0, 141.0, s.sv * 0.72, s.sh * 0.72, rx=88.0, ry=88.0, k=0.5523)
    node_top = G.oval_ring(bx1 - 88.0, 565.0, bx1 + 88.0, 741.0, s.sv * 0.72, s.sh * 0.72, rx=88.0, ry=88.0, k=0.5523)
    node_br = G.oval_ring(bx2 - 88.0, 405.0, bx2 + 88.0, 581.0, s.sv * 0.72, s.sh * 0.72, rx=88.0, ry=88.0, k=0.5523)
    branch_arm = G.stroke_mono(G.cubic_chain((bx1, 155.0), [((bx1, 315.0), (bx2, 265.0), (bx2, 415.0))]), s.sv * 0.78)
    pl[0xE0A0] = G.union_all([stem_main, branch_arm, node_bot, node_top, node_br])

    # E0A2: Padlock
    body = G.squircle(90.0, 10.0, 450.0, 395.0, rx=42.0, ry=42.0, k=s.super_k)
    keyhole = G.union_all([G.circle(270.0, 235.0, 46.0), G.stem(270.0, 115.0, 235.0, 38.0)])
    sh_o = G.squircle(155.0, 360.0, 385.0, 710.0, rx=115.0, ry=115.0, r_bl=(0, 0), r_br=(0, 0))
    sh_i = G.squircle(155.0 + 54.0, 340.0, 385.0 - 54.0, 710.0 - 54.0, rx=61.0, ry=61.0, r_bl=(0, 0), r_br=(0, 0))
    pl[0xE0A2] = G.union_all([G.diff(body, keyhole), G.diff(sh_o, sh_i)])

    # Powerline arrows, pills, and diagonals
    pl[0xE0B0] = G.polygon([(-2.0, y1), (W, cy), (-2.0, y0)])
    pl[0xE0B1] = G.intersect(G.stroke_mono(G.polyline([(0.0, y1), (W - t * 0.5, cy), (0.0, y0)]), t, cap=pathops.LineCap.SQUARE_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), G.rect(0.0, y0, W, y1))
    pl[0xE0B2] = G.polygon([(W + 2.0, y1), (0.0, cy), (W + 2.0, y0)])
    pl[0xE0B3] = G.intersect(G.stroke_mono(G.polyline([(W, y1), (t * 0.5, cy), (W, y0)]), t, cap=pathops.LineCap.SQUARE_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), G.rect(0.0, y0, W, y1))

    k = 0.55228475
    r_y = (y1 - y0) * 0.5
    pill_r = pathops.Path()
    pill_r.moveTo(-2.0, y0)
    pill_r.cubicTo(W * k, y0, W, cy - r_y * k, W, cy)
    pill_r.cubicTo(W, cy + r_y * k, W * k, y1, -2.0, y1)
    pill_r.close()
    pl[0xE0B4] = pill_r

    arc_r = pathops.Path()
    arc_r.moveTo(0.0, y0 + t * 0.5)
    arc_r.cubicTo((W - t * 0.5) * k, y0 + t * 0.5, W - t * 0.5, cy - r_y * k, W - t * 0.5, cy)
    arc_r.cubicTo(W - t * 0.5, cy + r_y * k, (W - t * 0.5) * k, y1 - t * 0.5, 0.0, y1 - t * 0.5)
    pl[0xE0B5] = G.intersect(G.stroke_mono(arc_r, t), G.rect(0.0, y0, W, y1))
    pl[0xE0B6] = G.mirror_x(pill_r, W * 0.5)
    pl[0xE0B7] = G.mirror_x(pl[0xE0B5], W * 0.5)

    pl[0xE0B8] = G.polygon([(-2.0, y0), (W, y0), (-2.0, y1)])
    pl[0xE0B9] = G.intersect(G.diag_bar(0.0, y1, W, y0, t, "perp"), G.rect(0.0, y0, W, y1))
    pl[0xE0BA] = G.polygon([(0.0, y0), (W + 2.0, y0), (W + 2.0, y1)])
    pl[0xE0BB] = G.intersect(G.diag_bar(0.0, y0, W, y1, t, "perp"), G.rect(0.0, y0, W, y1))
    pl[0xE0BC] = G.polygon([(-2.0, y1), (W, y1), (-2.0, y0)])
    pl[0xE0BD] = G.intersect(G.diag_bar(0.0, y0, W, y1, t, "perp"), G.rect(0.0, y0, W, y1))
    pl[0xE0BE] = G.polygon([(0.0, y1), (W + 2.0, y1), (W + 2.0, y0)])
    pl[0xE0BF] = G.intersect(G.diag_bar(0.0, y1, W, y0, t, "perp"), G.rect(0.0, y0, W, y1))
    return pl


def build_all_terminal(s: StyleConfig) -> dict[int, pathops.Path]:
    W = float(s.advance)
    y0, y1 = s.cell_bottom, s.cell_top
    H = y1 - y0
    cx, cy = W * 0.5, s.cell_mid_y
    glyphs: dict[int, pathops.Path] = {}

    for cp, arms in _BOX_ARMS.items():
        glyphs[cp] = _build_box_from_arms(arms, s)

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

    glyphs[0x256D] = _build_rounded_corner("dr", s)
    glyphs[0x256E] = _build_rounded_corner("dl", s)
    glyphs[0x256F] = _build_rounded_corner("ul", s)
    glyphs[0x2570] = _build_rounded_corner("ur", s)

    d_up = G.intersect(G.diag_bar(0.0, y0, W, y1, s.box_light, "perp"), G.rect(0.0, y0, W, y1))
    d_dn = G.intersect(G.diag_bar(0.0, y1, W, y0, s.box_light, "perp"), G.rect(0.0, y0, W, y1))
    glyphs[0x2571] = d_up
    glyphs[0x2572] = d_dn
    glyphs[0x2573] = G.union_all([d_up, d_dn])

    # Block Elements
    glyphs[0x2580] = G.rect(0.0, cy, W, y1)
    for i in range(1, 9):
        glyphs[0x2580 + i] = G.rect(0.0, y0, W, y0 + H * (i / 8.0))
    for i in range(1, 8):
        glyphs[0x2588 + i] = G.rect(0.0, y0, W * ((8 - i) / 8.0), y1)
    glyphs[0x2590] = G.rect(cx, y0, W, y1)
    glyphs[0x2591] = _build_shade("light", s)
    glyphs[0x2592] = _build_shade("medium", s)
    glyphs[0x2593] = _build_shade("dark", s)
    glyphs[0x2594] = G.rect(0.0, y1 - H / 8.0, W, y1)
    glyphs[0x2595] = G.rect(W * 7.0 / 8.0, y0, W, y1)

    quad_masks = {
        0x2596: 0b0001, 0x2597: 0b0010, 0x2598: 0b0100, 0x2599: 0b0111, 0x259A: 0b0110,
        0x259B: 0b1101, 0x259C: 0b1110, 0x259D: 0b1000, 0x259E: 0b1001, 0x259F: 0b1011,
    }
    q_rects = {
        0b0001: G.rect(0.0, y0, cx, cy), 0b0010: G.rect(cx, y0, W, cy),
        0b0100: G.rect(0.0, cy, cx, y1), 0b1000: G.rect(cx, cy, W, y1),
    }
    for cp, mask in quad_masks.items():
        glyphs[cp] = G.union_all([r for bit, r in q_rects.items() if mask & bit])

    # Geometric Shapes
    t_geo = s.sh * 0.92
    sq_r = 195.0
    glyphs[0x25A0] = G.rect(cx - sq_r, cy - sq_r, cx + sq_r, cy + sq_r)
    glyphs[0x25A1] = G.diff(G.rect(cx - sq_r, cy - sq_r, cx + sq_r, cy + sq_r), G.rect(cx - sq_r + t_geo, cy - sq_r + t_geo, cx + sq_r - t_geo, cy + sq_r - t_geo))
    glyphs[0x25AA] = G.rect(cx - 110.0, cy - 110.0, cx + 110.0, cy + 110.0)
    glyphs[0x25AB] = G.diff(G.rect(cx - 110.0, cy - 110.0, cx + 110.0, cy + 110.0), G.rect(cx - 110.0 + t_geo * 0.7, cy - 110.0 + t_geo * 0.7, cx + 110.0 - t_geo * 0.7, cy + 110.0 - t_geo * 0.7))

    tri_u = G.polygon([(cx, cy + 205.0), (cx + 205.0, cy - 160.0), (cx - 205.0, cy - 160.0)])
    tri_d = G.polygon([(cx, cy - 205.0), (cx + 205.0, cy + 160.0), (cx - 205.0, cy + 160.0)])
    tri_r = G.polygon([(cx + 195.0, cy), (cx - 160.0, cy + 195.0), (cx - 160.0, cy - 195.0)])
    tri_l = G.polygon([(cx - 195.0, cy), (cx + 160.0, cy + 195.0), (cx + 160.0, cy - 195.0)])
    glyphs[0x25B2] = tri_u
    glyphs[0x25B3] = G.stroke_mono(tri_u, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25B6] = tri_r
    glyphs[0x25B7] = G.stroke_mono(tri_r, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25B8] = G.scale(tri_r, 0.72, 0.72, cx, cy)
    glyphs[0x25BC] = tri_d
    glyphs[0x25BD] = G.stroke_mono(tri_d, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25BE] = G.scale(tri_d, 0.72, 0.72, cx, cy)
    glyphs[0x25C0] = tri_l
    glyphs[0x25C1] = G.stroke_mono(tri_l, t_geo, join=pathops.LineJoin.MITER_JOIN)

    dia = G.polygon([(cx, cy + 215.0), (cx + 215.0, cy), (cx, cy - 215.0), (cx - 215.0, cy)])
    glyphs[0x25C6] = dia
    glyphs[0x25C7] = G.stroke_mono(dia, t_geo, join=pathops.LineJoin.MITER_JOIN)
    glyphs[0x25CB] = G.oval_ring(cx - 200.0, cy - 200.0, cx + 200.0, cy + 200.0, t_geo, t_geo, rx=200.0, ry=200.0, k=0.5523)
    glyphs[0x25CF] = G.circle(cx, cy, 200.0)
    glyphs[0x25C9] = G.union_all([glyphs[0x25CB], G.circle(cx, cy, 94.0)])

    # Complete Braille Patterns (256 glyphs, square-cut Carbon dots!)
    braille_bits = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]
    bx_cols = [155.0, 385.0]
    by_rows = [710.0, 480.0, 250.0, 20.0]
    dot_d = max(s.sv * 1.44, 114.0)
    for mask in range(256):
        if mask == 0:
            glyphs[0x2800] = G.new_path()
            continue
        glyphs[0x2800 + mask] = G.union_all([
            G.dot(bx_cols[col], by_rows[row], dot_d)
            for bit, (col, row) in enumerate(braille_bits) if mask & (1 << bit)
        ])

    glyphs.update(_build_powerline(s))
    return glyphs
