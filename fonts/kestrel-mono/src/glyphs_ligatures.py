"""Programming ligatures for Kestrel Mono.

Every N-character ligature is built in local coordinates [0, N * 600] and then
shifted by -(N - 1) * 600 so it renders cleanly as the final glyph of an N-slot
OpenType `calt` sequence (preceded by N - 1 zero-outline `LIG` spacer glyphs of
advance width 600). This preserves exact per-character cursor alignment in every
terminal and code editor (VS Code, Neovim, Ghostty, iTerm2, Kitty, Alacritty).
"""

from __future__ import annotations
import math
import pathops
from .metrics import StyleConfig
from . import geom as G
from .glyphs_punct import OP_Y, build_asterisk, build_question, build_period, build_exclam, build_slash, build_bar


def _shift_for_slots(p: pathops.Path, n_slots: int, s: StyleConfig) -> pathops.Path:
    """Shift a ligature drawn in [0, n_slots * 600] into overhang coordinates [-(n-1)*600, 600]."""
    p = pathops.simplify(p, fix_winding=True)
    if s.is_italic:
        # Shear around optical center of the ligature span so it stays centered in its slots
        p = G.shear_italic(p, s.slant, pivot_y=OP_Y)
    dx = -(n_slots - 1) * s.advance
    return G.translate(p, dx, 0.0)


def _arrow_head_right(tip_x: float, cy: float, size: float, thickness: float) -> pathops.Path:
    cl = G.polyline([
        (tip_x - size, cy + size),
        (tip_x, cy),
        (tip_x - size, cy - size),
    ])
    return G.stroke_mono(cl, thickness, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)


def _arrow_head_left(tip_x: float, cy: float, size: float, thickness: float) -> pathops.Path:
    cl = G.polyline([
        (tip_x + size, cy + size),
        (tip_x, cy),
        (tip_x + size, cy - size),
    ])
    return G.stroke_mono(cl, thickness, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)


def _single_arrow(n: int, direction: str, s: StyleConfig) -> pathops.Path:
    W = n * s.advance
    L, R = 80.0, W - 80.0
    t = s.sh * 1.00
    head = 205.0
    parts = []
    if direction == "right":
        parts.append(G.bar(L, R - 26.0, OP_Y, t))
        parts.append(_arrow_head_right(R - 14.0, OP_Y, head, t))
    elif direction == "left":
        parts.append(G.bar(L + 26.0, R, OP_Y, t))
        parts.append(_arrow_head_left(L + 14.0, OP_Y, head, t))
    else:  # both
        parts.append(G.bar(L + 26.0, R - 26.0, OP_Y, t))
        parts.append(_arrow_head_left(L + 14.0, OP_Y, head * 0.94, t))
        parts.append(_arrow_head_right(R - 14.0, OP_Y, head * 0.94, t))
    return _shift_for_slots(G.union_all(parts), n, s)


def _fat_arrow(n: int, direction: str, s: StyleConfig) -> pathops.Path:
    W = n * s.advance
    L, R = 78.0, W - 78.0
    t = s.sh * 0.98
    gap = 94.0
    head = 235.0
    parts = []
    if direction == "right":
        tip_x = R - 14.0
        parts.append(G.bar(L, tip_x - gap * 0.85, OP_Y + gap, t))
        parts.append(G.bar(L, tip_x - gap * 0.85, OP_Y - gap, t))
        parts.append(_arrow_head_right(tip_x, OP_Y, head, t))
    elif direction == "left":
        tip_x = L + 14.0
        parts.append(G.bar(tip_x + gap * 0.85, R, OP_Y + gap, t))
        parts.append(G.bar(tip_x + gap * 0.85, R, OP_Y - gap, t))
        parts.append(_arrow_head_left(tip_x, OP_Y, head, t))
    else:  # <=>
        tip_l = L + 14.0
        tip_r = R - 14.0
        parts.append(G.bar(tip_l + gap * 0.85, tip_r - gap * 0.85, OP_Y + gap, t))
        parts.append(G.bar(tip_l + gap * 0.85, tip_r - gap * 0.85, OP_Y - gap, t))
        parts.append(_arrow_head_left(tip_l, OP_Y, head * 0.94, t))
        parts.append(_arrow_head_right(tip_r, OP_Y, head * 0.94, t))
    return _shift_for_slots(G.union_all(parts), n, s)


def build_all_ligatures(s: StyleConfig) -> dict[str, pathops.Path]:
    """Return dictionary mapping ligature glyph names to overhanging paths."""
    W2 = 2 * s.advance
    W3 = 3 * s.advance
    W4 = 4 * s.advance
    t = s.sh * 1.00
    sv = s.sv
    ligs: dict[str, pathops.Path] = {
        "LIG": G.new_path(),  # Empty 600u monospace spacer
    }

    # --- Arrows ---
    ligs["hyphen_greater.liga"] = _single_arrow(2, "right", s)          # ->
    ligs["less_hyphen.liga"] = _single_arrow(2, "left", s)              # <-
    ligs["hyphen_hyphen_greater.liga"] = _single_arrow(3, "right", s)   # -->
    ligs["less_hyphen_hyphen.liga"] = _single_arrow(3, "left", s)       # <--
    ligs["less_hyphen_greater.liga"] = _single_arrow(3, "both", s)      # <->
    ligs["equal_greater.liga"] = _fat_arrow(2, "right", s)              # =>
    ligs["equal_equal_greater.liga"] = _fat_arrow(3, "right", s)        # ==>
    ligs["less_equal_equal.liga"] = _fat_arrow(3, "left", s)            # <==
    ligs["less_equal_greater.liga"] = _fat_arrow(3, "both", s)          # <=>

    # --- Equality & Comparisons ---
    # == (wide unified double bar)
    gap2 = 94.0
    ligs["equal_equal.liga"] = _shift_for_slots(G.union_all([
        G.bar(84.0, W2 - 84.0, OP_Y + gap2, t),
        G.bar(84.0, W2 - 84.0, OP_Y - gap2, t),
    ]), 2, s)

    # === (crisp 3-bar identity ≡)
    gap3 = 148.0
    t3 = s.sh * 0.92
    ligs["equal_equal_equal.liga"] = _shift_for_slots(G.union_all([
        G.bar(84.0, W3 - 84.0, OP_Y + gap3, t3),
        G.bar(84.0, W3 - 84.0, OP_Y, t3),
        G.bar(84.0, W3 - 84.0, OP_Y - gap3, t3),
    ]), 3, s)

    # != (2-cell slashed ≠)
    neq_bars = G.union_all([
        G.bar(88.0, W2 - 88.0, OP_Y + gap2, t),
        G.bar(88.0, W2 - 88.0, OP_Y - gap2, t),
        G.diag_bar(W2 * 0.5 - 150.0, OP_Y - 245.0, W2 * 0.5 + 150.0, OP_Y + 245.0, t * 0.96, "perp"),
    ])
    ligs["exclam_equal.liga"] = _shift_for_slots(neq_bars, 2, s)

    # !== (3-cell slashed ≢)
    neq3 = G.union_all([
        G.bar(88.0, W3 - 88.0, OP_Y + gap3, t3),
        G.bar(88.0, W3 - 88.0, OP_Y, t3),
        G.bar(88.0, W3 - 88.0, OP_Y - gap3, t3),
        G.diag_bar(W3 * 0.5 - 170.0, OP_Y - 275.0, W3 * 0.5 + 170.0, OP_Y + 275.0, t * 0.96, "perp"),
    ])
    ligs["exclam_equal_equal.liga"] = _shift_for_slots(neq3, 3, s)

    # <= (2-cell crisp ≤ with parallel angled bar like JetBrains Mono!)
    le_l, le_r = 215.0, W2 - 215.0
    le_chev = G.stroke_mono(
        G.polyline([(le_r, OP_Y + 230.0), (le_l + 24.0, OP_Y + 62.0), (le_r, OP_Y - 106.0)]),
        t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0,
    )
    le_bar = G.bar(le_l + 10.0, le_r, OP_Y - 222.0, t)
    ligs["less_equal.liga"] = _shift_for_slots(G.union_all([le_chev, le_bar]), 2, s)

    # >= (2-cell crisp ≥)
    ge_chev = G.stroke_mono(
        G.polyline([(le_l, OP_Y + 230.0), (le_r - 24.0, OP_Y + 62.0), (le_l, OP_Y - 106.0)]),
        t, cap=pathops.LineCap.BUTT_CAP, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0,
    )
    ge_bar = G.bar(le_l, le_r - 10.0, OP_Y - 222.0, t)
    ligs["greater_equal.liga"] = _shift_for_slots(G.union_all([ge_chev, ge_bar]), 2, s)

    # ~= (tilde over horizontal bar)
    tx0, tx1 = 155.0, W2 - 155.0
    tmx = W2 * 0.5
    ty = OP_Y + 86.0
    t_cl = G.cubic_chain(
        (tx0, ty - 34.0),
        [
            ((tx0 + 135.0, ty + 110.0), (tmx - 125.0, ty + 110.0), (tmx, ty)),
            ((tmx + 125.0, ty - 110.0), (tx1 - 135.0, ty - 110.0), (tx1, ty + 34.0)),
        ],
    )
    tilde_top = G.stroke_aniso(t_cl, sv * 0.90, t * 0.96, cap=pathops.LineCap.BUTT_CAP)
    tilde_eq = G.union_all([tilde_top, G.bar(tx0, tx1, OP_Y - 104.0, t)])
    ligs["asciitilde_equal.liga"] = _shift_for_slots(tilde_eq, 2, s)

    # --- Pipelines |> and <| ---
    # |> crisp hollow pipeline triangle ▷
    pl_l, pl_r = 185.0, W2 - 175.0
    pl_h = 228.0
    pipe_r = G.stroke_mono(
        G.polyline([(pl_l, OP_Y + pl_h), (pl_r, OP_Y), (pl_l, OP_Y - pl_h)], close=True),
        t * 0.96, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0,
    )
    ligs["bar_greater.liga"] = _shift_for_slots(pipe_r, 2, s)

    pipe_l = G.stroke_mono(
        G.polyline([(pl_r, OP_Y + pl_h), (pl_l, OP_Y), (pl_r, OP_Y - pl_h)], close=True),
        t * 0.96, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0,
    )
    ligs["less_bar.liga"] = _shift_for_slots(pipe_l, 2, s)

    # --- Colons ::, ::=, := (vertically centered around OP_Y!) ---
    dot_d = sv * 1.48
    dot_sep_y = 148.0
    # ::
    c1x, c2x = W2 * 0.5 - 165.0, W2 * 0.5 + 165.0
    ligs["colon_colon.liga"] = _shift_for_slots(G.union_all([
        G.dot(c1x, OP_Y + dot_sep_y, dot_d),
        G.dot(c1x, OP_Y - dot_sep_y, dot_d),
        G.dot(c2x, OP_Y + dot_sep_y, dot_d),
        G.dot(c2x, OP_Y - dot_sep_y, dot_d),
    ]), 2, s)

    # := (walrus / Go short assignment: centered colon + clean =)
    ligs["colon_equal.liga"] = _shift_for_slots(G.union_all([
        G.dot(280.0, OP_Y + dot_sep_y, dot_d),
        G.dot(280.0, OP_Y - dot_sep_y, dot_d),
        G.bar(495.0, W2 - 90.0, OP_Y + gap2, t),
        G.bar(495.0, W2 - 90.0, OP_Y - gap2, t),
    ]), 2, s)

    # ::= (BNF / assignment)
    ligs["colon_colon_equal.liga"] = _shift_for_slots(G.union_all([
        G.dot(230.0, OP_Y + dot_sep_y, dot_d),
        G.dot(230.0, OP_Y - dot_sep_y, dot_d),
        G.dot(555.0, OP_Y + dot_sep_y, dot_d),
        G.dot(555.0, OP_Y - dot_sep_y, dot_d),
        G.bar(810.0, W3 - 90.0, OP_Y + gap2, t),
        G.bar(810.0, W3 - 90.0, OP_Y - gap2, t),
    ]), 3, s)

    # --- Bitwise shifts << and >> ---
    ch_h = 200.0
    ch_w = 340.0
    # <<
    ll1 = G.stroke_mono(G.polyline([(155.0 + ch_w, OP_Y + ch_h), (155.0, OP_Y), (155.0 + ch_w, OP_Y - ch_h)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    ll2 = G.translate(ll1, 475.0, 0.0)
    ligs["less_less.liga"] = _shift_for_slots(G.union_all([ll1, ll2]), 2, s)

    # >>
    gg1 = G.stroke_mono(G.polyline([(W2 - 155.0 - ch_w, OP_Y + ch_h), (W2 - 155.0, OP_Y), (W2 - 155.0 - ch_w, OP_Y - ch_h)]), t, join=pathops.LineJoin.MITER_JOIN, miter_limit=6.0)
    gg2 = G.translate(gg1, -475.0, 0.0)
    ligs["greater_greater.liga"] = _shift_for_slots(G.union_all([gg1, gg2]), 2, s)

    # --- ++ and -- and --- ---
    # ++ (connected double plus)
    p1x, p2x = W2 * 0.5 - 235.0, W2 * 0.5 + 235.0
    ligs["plus_plus.liga"] = _shift_for_slots(G.union_all([
        G.bar(110.0, W2 - 110.0, OP_Y, t),
        G.stem(p1x, OP_Y - 210.0, OP_Y + 210.0, t),
        G.stem(p2x, OP_Y - 210.0, OP_Y + 210.0, t),
    ]), 2, s)

    # -- (sleek unified double dash)
    ligs["hyphen_hyphen.liga"] = _shift_for_slots(G.bar(88.0, W2 - 88.0, OP_Y, t), 2, s)

    # --- (3-cell continuous dash rule)
    ligs["hyphen_hyphen_hyphen.liga"] = _shift_for_slots(G.bar(80.0, W3 - 80.0, OP_Y, t), 3, s)

    # --- Comments //, /*, */, <!-- ---
    # // (harmonized closer double slash)
    sl_base = G.diag_bar(0.0, -135.0, 395.0, 765.0, s.sd * 0.94, "horizontal")
    sl1 = G.translate(sl_base, 175.0, 0.0)
    sl2 = G.translate(sl_base, 610.0, 0.0)
    ligs["slash_slash.liga"] = _shift_for_slots(G.union_all([sl1, sl2]), 2, s)

    # /* and */ (asterisk centered cleanly on OP_Y!)
    ast_mid = build_asterisk(s, cy=OP_Y, radius=192.0)
    # Undo italic if build_asterisk sheared it, since _shift_for_slots applies italic uniformly
    if s.is_italic:
        ast_mid = G.shear_italic(ast_mid, -s.slant, pivot_y=s.x_height * 0.5)
    sl_single = G.diag_bar(102.0, -135.0, 498.0, 765.0, s.sd * 0.94, "horizontal")
    ligs["slash_asterisk.liga"] = _shift_for_slots(G.union_all([
        G.translate(sl_single, 38.0, 0.0),
        G.translate(ast_mid, 565.0, 0.0),
    ]), 2, s)
    ligs["asterisk_slash.liga"] = _shift_for_slots(G.union_all([
        G.translate(ast_mid, 35.0, 0.0),
        G.translate(sl_single, 562.0, 0.0),
    ]), 2, s)

    # <!-- (4-cell sleek HTML comment open: < + ! + connected --)
    ex_stem = G.polygon([
        (760.0 - sv * 0.52, s.cap_height - 25.0),
        (760.0 + sv * 0.52, s.cap_height - 25.0),
        (760.0 + sv * 0.40, 210.0),
        (760.0 - sv * 0.40, 210.0),
    ])
    ex_dot = G.dot(760.0, sv * 0.72, sv * 1.42)
    html_chev = _arrow_head_left(135.0, OP_Y, 200.0, t)
    html_bar = G.bar(1015.0, W4 - 84.0, OP_Y, t)
    ligs["less_exclam_hyphen_hyphen.liga"] = _shift_for_slots(G.union_all([html_chev, ex_stem, ex_dot, html_bar]), 4, s)

    # --- ||, ..., ??, ?. ---
    # || (harmonized optical spacing)
    ligs["bar_bar.liga"] = _shift_for_slots(G.union_all([
        G.stem(W2 * 0.5 - 175.0, -170.0, 775.0, sv * 0.92),
        G.stem(W2 * 0.5 + 175.0, -170.0, 775.0, sv * 0.92),
    ]), 2, s)

    # ... (evenly balanced 3-cell ellipsis)
    ed = sv * 1.54
    ligs["period_period_period.liga"] = _shift_for_slots(G.union_all([
        G.dot(360.0, ed * 0.5 - 6.0, ed),
        G.dot(900.0, ed * 0.5 - 6.0, ed),
        G.dot(1440.0, ed * 0.5 - 6.0, ed),
    ]), 3, s)

    # ?? and ?. (harmonized nullish coalescing & optional chaining)
    q_raw = build_question(s)
    p_raw = build_period(s)
    if s.is_italic:
        q_raw = G.shear_italic(q_raw, -s.slant, pivot_y=s.x_height * 0.5)
        p_raw = G.shear_italic(p_raw, -s.slant, pivot_y=s.x_height * 0.5)
    ligs["question_question.liga"] = _shift_for_slots(G.union_all([
        G.translate(q_raw, 42.0, 0.0),
        G.translate(q_raw, 558.0, 0.0),
    ]), 2, s)
    ligs["question_period.liga"] = _shift_for_slots(G.union_all([
        G.translate(q_raw, 55.0, 0.0),
        G.translate(p_raw, 515.0, 0.0),
    ]), 2, s)

    return ligs
