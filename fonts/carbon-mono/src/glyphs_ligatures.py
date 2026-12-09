"""Programming ligatures for Carbon Mono (compact 540u monospace cell multiples).

Every N-character ligature is drawn in [0, N * 540] and shifted by -(N - 1) * 540
to pair cleanly with N - 1 `LIG` spacers of advance width 540.
"""

from __future__ import annotations
import pathops
from .metrics import StyleConfig
from . import geom as G
from .glyphs_punct import OP_Y, build_asterisk, build_question, build_period


def _shift_for_slots(p: pathops.Path, n_slots: int, s: StyleConfig) -> pathops.Path:
    p = pathops.simplify(p, fix_winding=True)
    if s.is_italic:
        p = G.shear_italic(p, s.slant, pivot_y=OP_Y)
    return G.translate(p, -(n_slots - 1) * s.advance, 0.0)


def _arrow_head_right(tip_x: float, cy: float, size: float, thickness: float) -> pathops.Path:
    cl = G.polyline([(tip_x - size, cy + size), (tip_x, cy), (tip_x - size, cy - size)])
    return G.stroke_mono(cl, thickness, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)


def _arrow_head_left(tip_x: float, cy: float, size: float, thickness: float) -> pathops.Path:
    cl = G.polyline([(tip_x + size, cy + size), (tip_x, cy), (tip_x + size, cy - size)])
    return G.stroke_mono(cl, thickness, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)


def _single_arrow(n: int, direction: str, s: StyleConfig) -> pathops.Path:
    W = n * s.advance
    L, R = 68.0, W - 68.0
    t = s.sh * 1.00
    head = 192.0
    parts = []
    if direction == "right":
        parts = [G.bar(L, R - 24.0, OP_Y, t), _arrow_head_right(R - 12.0, OP_Y, head, t)]
    elif direction == "left":
        parts = [G.bar(L + 24.0, R, OP_Y, t), _arrow_head_left(L + 12.0, OP_Y, head, t)]
    else:
        parts = [
            G.bar(L + 24.0, R - 24.0, OP_Y, t),
            _arrow_head_left(L + 12.0, OP_Y, head * 0.94, t),
            _arrow_head_right(R - 12.0, OP_Y, head * 0.94, t),
        ]
    return _shift_for_slots(G.union_all(parts), n, s)


def _fat_arrow(n: int, direction: str, s: StyleConfig) -> pathops.Path:
    W = n * s.advance
    L, R = 66.0, W - 66.0
    t = s.sh * 0.98
    gap = 90.0
    head = 220.0
    parts = []
    if direction == "right":
        tip_x = R - 12.0
        parts = [G.bar(L, tip_x - gap * 0.85, OP_Y + gap, t), G.bar(L, tip_x - gap * 0.85, OP_Y - gap, t), _arrow_head_right(tip_x, OP_Y, head, t)]
    elif direction == "left":
        tip_x = L + 12.0
        parts = [G.bar(tip_x + gap * 0.85, R, OP_Y + gap, t), G.bar(tip_x + gap * 0.85, R, OP_Y - gap, t), _arrow_head_left(tip_x, OP_Y, head, t)]
    else:
        tip_l, tip_r = L + 12.0, R - 12.0
        parts = [
            G.bar(tip_l + gap * 0.85, tip_r - gap * 0.85, OP_Y + gap, t),
            G.bar(tip_l + gap * 0.85, tip_r - gap * 0.85, OP_Y - gap, t),
            _arrow_head_left(tip_l, OP_Y, head * 0.94, t),
            _arrow_head_right(tip_r, OP_Y, head * 0.94, t),
        ]
    return _shift_for_slots(G.union_all(parts), n, s)


def build_all_ligatures(s: StyleConfig) -> dict[str, pathops.Path]:
    W2 = 2 * s.advance
    W3 = 3 * s.advance
    W4 = 4 * s.advance
    t = s.sh * 1.00
    sv = s.sv
    ligs: dict[str, pathops.Path] = {"LIG": G.new_path()}

    # Arrows
    ligs["hyphen_greater.liga"] = _single_arrow(2, "right", s)
    ligs["less_hyphen.liga"] = _single_arrow(2, "left", s)
    ligs["hyphen_hyphen_greater.liga"] = _single_arrow(3, "right", s)
    ligs["less_hyphen_hyphen.liga"] = _single_arrow(3, "left", s)
    ligs["less_hyphen_greater.liga"] = _single_arrow(3, "both", s)
    ligs["equal_greater.liga"] = _fat_arrow(2, "right", s)
    ligs["equal_equal_greater.liga"] = _fat_arrow(3, "right", s)
    ligs["less_equal_equal.liga"] = _fat_arrow(3, "left", s)
    ligs["less_equal_greater.liga"] = _fat_arrow(3, "both", s)

    # Equality & Comparisons
    gap2 = 92.0
    ligs["equal_equal.liga"] = _shift_for_slots(G.union_all([
        G.bar(72.0, W2 - 72.0, OP_Y + gap2, t),
        G.bar(72.0, W2 - 72.0, OP_Y - gap2, t),
    ]), 2, s)

    gap3 = 144.0
    t3 = s.sh * 0.92
    ligs["equal_equal_equal.liga"] = _shift_for_slots(G.union_all([
        G.bar(72.0, W3 - 72.0, OP_Y + gap3, t3),
        G.bar(72.0, W3 - 72.0, OP_Y, t3),
        G.bar(72.0, W3 - 72.0, OP_Y - gap3, t3),
    ]), 3, s)

    ligs["exclam_equal.liga"] = _shift_for_slots(G.union_all([
        G.bar(74.0, W2 - 74.0, OP_Y + gap2, t),
        G.bar(74.0, W2 - 74.0, OP_Y - gap2, t),
        G.diag_bar(W2 * 0.5 - 138.0, OP_Y - 240.0, W2 * 0.5 + 138.0, OP_Y + 240.0, t * 0.96, "perp"),
    ]), 2, s)

    ligs["exclam_equal_equal.liga"] = _shift_for_slots(G.union_all([
        G.bar(74.0, W3 - 74.0, OP_Y + gap3, t3),
        G.bar(74.0, W3 - 74.0, OP_Y, t3),
        G.bar(74.0, W3 - 74.0, OP_Y - gap3, t3),
        G.diag_bar(W3 * 0.5 - 158.0, OP_Y - 268.0, W3 * 0.5 + 158.0, OP_Y + 268.0, t * 0.96, "perp"),
    ]), 3, s)

    le_l, le_r = 192.0, W2 - 192.0
    ligs["less_equal.liga"] = _shift_for_slots(G.union_all([
        G.stroke_mono(G.polyline([(le_r, OP_Y + 220.0), (le_l + 20.0, OP_Y + 60.0), (le_r, OP_Y - 100.0)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0),
        G.bar(le_l + 8.0, le_r, OP_Y - 216.0, t),
    ]), 2, s)
    ligs["greater_equal.liga"] = _shift_for_slots(G.union_all([
        G.stroke_mono(G.polyline([(le_l, OP_Y + 220.0), (le_r - 20.0, OP_Y + 60.0), (le_l, OP_Y - 100.0)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0),
        G.bar(le_l, le_r - 8.0, OP_Y - 216.0, t),
    ]), 2, s)

    tx0, tx1, tmx = 136.0, W2 - 136.0, W2 * 0.5
    ty = OP_Y + 84.0
    t_cl = G.cubic_chain(
        (tx0, ty - 32.0),
        [
            ((tx0 + 122.0, ty + 104.0), (tmx - 112.0, ty + 104.0), (tmx, ty)),
            ((tmx + 112.0, ty - 104.0), (tx1 - 122.0, ty - 104.0), (tx1, ty + 32.0)),
        ],
    )
    ligs["asciitilde_equal.liga"] = _shift_for_slots(G.union_all([
        G.stroke_aniso(t_cl, sv * 0.90, t * 0.96, cap=pathops.LineCap.BUTT_CAP),
        G.bar(tx0, tx1, OP_Y - 102.0, t),
    ]), 2, s)

    # Pipelines |> <|
    pl_l, pl_r, pl_h = 165.0, W2 - 155.0, 218.0
    ligs["bar_greater.liga"] = _shift_for_slots(
        G.stroke_mono(G.polyline([(pl_l, OP_Y + pl_h), (pl_r, OP_Y), (pl_l, OP_Y - pl_h)], close=True), t * 0.96, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), 2, s,
    )
    ligs["less_bar.liga"] = _shift_for_slots(
        G.stroke_mono(G.polyline([(pl_r, OP_Y + pl_h), (pl_l, OP_Y), (pl_r, OP_Y - pl_h)], close=True), t * 0.96, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0), 2, s,
    )

    # Colons ::, :=, ::=
    dot_d = sv * 1.48
    dy = 144.0
    c1x, c2x = W2 * 0.5 - 148.0, W2 * 0.5 + 148.0
    ligs["colon_colon.liga"] = _shift_for_slots(G.union_all([
        G.dot(c1x, OP_Y + dy, dot_d), G.dot(c1x, OP_Y - dy, dot_d),
        G.dot(c2x, OP_Y + dy, dot_d), G.dot(c2x, OP_Y - dy, dot_d),
    ]), 2, s)

    ligs["colon_equal.liga"] = _shift_for_slots(G.union_all([
        G.dot(252.0, OP_Y + dy, dot_d), G.dot(252.0, OP_Y - dy, dot_d),
        G.bar(445.0, W2 - 78.0, OP_Y + gap2, t), G.bar(445.0, W2 - 78.0, OP_Y - gap2, t),
    ]), 2, s)

    ligs["colon_colon_equal.liga"] = _shift_for_slots(G.union_all([
        G.dot(206.0, OP_Y + dy, dot_d), G.dot(206.0, OP_Y - dy, dot_d),
        G.dot(498.0, OP_Y + dy, dot_d), G.dot(498.0, OP_Y - dy, dot_d),
        G.bar(728.0, W3 - 78.0, OP_Y + gap2, t), G.bar(728.0, W3 - 78.0, OP_Y - gap2, t),
    ]), 3, s)

    # Bitwise << >>
    ch_h, ch_w = 192.0, 305.0
    ll1 = G.stroke_mono(G.polyline([(136.0 + ch_w, OP_Y + ch_h), (136.0, OP_Y), (136.0 + ch_w, OP_Y - ch_h)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    ligs["less_less.liga"] = _shift_for_slots(G.union_all([ll1, G.translate(ll1, 428.0, 0.0)]), 2, s)
    gg1 = G.stroke_mono(G.polyline([(W2 - 136.0 - ch_w, OP_Y + ch_h), (W2 - 136.0, OP_Y), (W2 - 136.0 - ch_w, OP_Y - ch_h)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    ligs["greater_greater.liga"] = _shift_for_slots(G.union_all([gg1, G.translate(gg1, -428.0, 0.0)]), 2, s)

    # ++ -- ---
    p1x, p2x = W2 * 0.5 - 210.0, W2 * 0.5 + 210.0
    ligs["plus_plus.liga"] = _shift_for_slots(G.union_all([
        G.bar(96.0, W2 - 96.0, OP_Y, t),
        G.stem(p1x, OP_Y - 196.0, OP_Y + 196.0, t),
        G.stem(p2x, OP_Y - 196.0, OP_Y + 196.0, t),
    ]), 2, s)
    ligs["hyphen_hyphen.liga"] = _shift_for_slots(G.bar(76.0, W2 - 76.0, OP_Y, t), 2, s)
    ligs["hyphen_hyphen_hyphen.liga"] = _shift_for_slots(G.bar(68.0, W3 - 68.0, OP_Y, t), 3, s)

    # Comments // /* */ <!--
    sl_base = G.diag_bar(0.0, -135.0, 355.0, 770.0, s.sd * 0.94, "horizontal")
    ligs["slash_slash.liga"] = _shift_for_slots(G.union_all([G.translate(sl_base, 156.0, 0.0), G.translate(sl_base, 548.0, 0.0)]), 2, s)

    ast_mid = build_asterisk(s, cy=OP_Y, radius=182.0)
    if s.is_italic:
        ast_mid = G.shear_italic(ast_mid, -s.slant, pivot_y=s.x_height * 0.5)
    sl_single = G.diag_bar(86.0, -135.0, 454.0, 770.0, s.sd * 0.94, "horizontal")
    ligs["slash_asterisk.liga"] = _shift_for_slots(G.union_all([G.translate(sl_single, 32.0, 0.0), G.translate(ast_mid, 512.0, 0.0)]), 2, s)
    ligs["asterisk_slash.liga"] = _shift_for_slots(G.union_all([G.translate(ast_mid, 28.0, 0.0), G.translate(sl_single, 508.0, 0.0)]), 2, s)

    ex_stem = G.polygon([
        (685.0 - sv * 0.52, s.cap_height - 25.0),
        (685.0 + sv * 0.52, s.cap_height - 25.0),
        (685.0 + sv * 0.40, 210.0),
        (685.0 - sv * 0.40, 210.0),
    ])
    ex_dot = G.dot(685.0, sv * 0.72, sv * 1.42)
    ligs["less_exclam_hyphen_hyphen.liga"] = _shift_for_slots(G.union_all([
        _arrow_head_left(120.0, OP_Y, 190.0, t),
        ex_stem, ex_dot,
        G.bar(918.0, W4 - 72.0, OP_Y, t),
    ]), 4, s)

    # || ... ?? ?.
    ligs["bar_bar.liga"] = _shift_for_slots(G.union_all([
        G.stem(W2 * 0.5 - 156.0, -170.0, 778.0, sv * 0.92),
        G.stem(W2 * 0.5 + 156.0, -170.0, 778.0, sv * 0.92),
    ]), 2, s)

    ed = sv * 1.54
    ligs["period_period_period.liga"] = _shift_for_slots(G.union_all([
        G.dot(324.0, ed * 0.48 - 4.0, ed),
        G.dot(810.0, ed * 0.48 - 4.0, ed),
        G.dot(1296.0, ed * 0.48 - 4.0, ed),
    ]), 3, s)

    q_raw = build_question(s)
    p_raw = build_period(s)
    if s.is_italic:
        q_raw = G.shear_italic(q_raw, -s.slant, pivot_y=s.x_height * 0.5)
        p_raw = G.shear_italic(p_raw, -s.slant, pivot_y=s.x_height * 0.5)
    ligs["question_question.liga"] = _shift_for_slots(G.union_all([G.translate(q_raw, 36.0, 0.0), G.translate(q_raw, 504.0, 0.0)]), 2, s)
    ligs["question_period.liga"] = _shift_for_slots(G.union_all([G.translate(q_raw, 48.0, 0.0), G.translate(p_raw, 464.0, 0.0)]), 2, s)

    return ligs
