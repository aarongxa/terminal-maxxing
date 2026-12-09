"""Analytical cubic Bezier & Skia PathOps geometry engine for Carbon Mono.

Tuned for taut rectilinear superellipse geometry, crisp square-cut industrial
dots, chamfered technical shapes, and full 1000-UPM anisotropic path stroking.
"""

from __future__ import annotations
import math
import pathops
from typing import Iterable, Sequence, Tuple

Point = Tuple[float, float]


def new_path() -> pathops.Path:
    return pathops.Path()


def union_all(paths: Iterable[pathops.Path]) -> pathops.Path:
    valid = [p for p in paths if p is not None and len(p.verbs) > 0]
    if not valid:
        return pathops.Path()
    if len(valid) == 1:
        return pathops.simplify(valid[0], fix_winding=True)
    out = pathops.Path()
    pathops.union(valid, out.getPen())
    return pathops.simplify(out, fix_winding=True)


def diff(base: pathops.Path, cutout: pathops.Path) -> pathops.Path:
    if cutout is None or len(cutout.verbs) == 0:
        return pathops.simplify(base, fix_winding=True)
    res = pathops.op(base, cutout, pathops.PathOp.DIFFERENCE, fix_winding=True)
    return pathops.simplify(res, fix_winding=True)


def intersect(a: pathops.Path, b: pathops.Path) -> pathops.Path:
    res = pathops.op(a, b, pathops.PathOp.INTERSECTION, fix_winding=True)
    return pathops.simplify(res, fix_winding=True)


def translate(p: pathops.Path, dx: float, dy: float) -> pathops.Path:
    if len(p.verbs) == 0:
        return new_path()
    return p.transform(1.0, 0.0, 0.0, 1.0, dx, dy)


def scale(p: pathops.Path, sx: float, sy: float, cx: float = 0.0, cy: float = 0.0) -> pathops.Path:
    if len(p.verbs) == 0:
        return new_path()
    out = p
    if cx != 0.0 or cy != 0.0:
        out = out.transform(1.0, 0.0, 0.0, 1.0, -cx, -cy)
    out = out.transform(sx, 0.0, 0.0, sy, 0.0, 0.0)
    if cx != 0.0 or cy != 0.0:
        out = out.transform(1.0, 0.0, 0.0, 1.0, cx, cy)
    return out


def mirror_x(p: pathops.Path, cx: float) -> pathops.Path:
    out = scale(p, -1.0, 1.0, cx, 0.0)
    return pathops.simplify(out, fix_winding=True)


def mirror_y(p: pathops.Path, cy: float) -> pathops.Path:
    out = scale(p, 1.0, -1.0, 0.0, cy)
    return pathops.simplify(out, fix_winding=True)


def rotate(p: pathops.Path, deg: float, cx: float = 0.0, cy: float = 0.0) -> pathops.Path:
    if len(p.verbs) == 0:
        return new_path()
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    out = p
    if cx != 0.0 or cy != 0.0:
        out = out.transform(1.0, 0.0, 0.0, 1.0, -cx, -cy)
    out = out.transform(c, s, -s, c, 0.0, 0.0)
    if cx != 0.0 or cy != 0.0:
        out = out.transform(1.0, 0.0, 0.0, 1.0, cx, cy)
    return out


def shear_italic(p: pathops.Path, slant: float, pivot_y: float = 270.0) -> pathops.Path:
    if slant == 0.0 or len(p.verbs) == 0:
        return p
    out = p.transform(1.0, 0.0, slant, 1.0, -slant * pivot_y, 0.0)
    return pathops.simplify(out, fix_winding=True)


def rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    p = pathops.Path()
    p.moveTo(xa, ya)
    p.lineTo(xb, ya)
    p.lineTo(xb, yb)
    p.lineTo(xa, yb)
    p.close()
    return p


def polygon(pts: Sequence[Point]) -> pathops.Path:
    p = pathops.Path()
    if len(pts) < 3:
        return p
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    return pathops.simplify(p, fix_winding=True)


def stem(x_center: float, y0: float, y1: float, width: float) -> pathops.Path:
    return rect(x_center - width / 2.0, y0, x_center + width / 2.0, y1)


def bar(x0: float, x1: float, y_center: float, thickness: float) -> pathops.Path:
    return rect(x0, y_center - thickness / 2.0, x1, y_center + thickness / 2.0)


def diag_bar(x0: float, y0: float, x1: float, y1: float, width: float, flat_caps: str = "horizontal") -> pathops.Path:
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return new_path()
    if flat_caps == "horizontal" and abs(dy) > 1e-3:
        hw = width * length / abs(dy)
        return polygon([
            (x0 - hw / 2.0, y0),
            (x0 + hw / 2.0, y0),
            (x1 + hw / 2.0, y1),
            (x1 - hw / 2.0, y1),
        ])
    elif flat_caps == "vertical" and abs(dx) > 1e-3:
        vh = width * length / abs(dx)
        return polygon([
            (x0, y0 - vh / 2.0),
            (x1, y1 - vh / 2.0),
            (x1, y1 + vh / 2.0),
            (x0, y0 + vh / 2.0),
        ])
    else:
        nx = -dy / length * (width / 2.0)
        ny = dx / length * (width / 2.0)
        return polygon([
            (x0 - nx, y0 - ny),
            (x0 + nx, y0 + ny),
            (x1 + nx, y1 + ny),
            (x1 - nx, y1 - ny),
        ])


def squircle(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    rx: float,
    ry: float | None = None,
    k: float = 0.68,
    r_tl: tuple[float, float] | None = None,
    r_tr: tuple[float, float] | None = None,
    r_br: tuple[float, float] | None = None,
    r_bl: tuple[float, float] | None = None,
) -> pathops.Path:
    """Taut rectilinear industrial superellipse (Carbon Mono's signature curve)."""
    if ry is None:
        ry = rx
    w = x1 - x0
    h = y1 - y0
    if w <= 0 or h <= 0:
        return new_path()

    def clamp_r(pair: tuple[float, float] | None) -> tuple[float, float]:
        crx, cry = pair if pair is not None else (rx, ry)
        return (min(max(crx, 0.0), w / 2.0), min(max(cry, 0.0), h / 2.0))

    bl_x, bl_y = clamp_r(r_bl)
    br_x, br_y = clamp_r(r_br)
    tr_x, tr_y = clamp_r(r_tr)
    tl_x, tl_y = clamp_r(r_tl)

    p = pathops.Path()
    p.moveTo(x0 + bl_x, y0)
    if x1 - br_x > x0 + bl_x + 1e-4:
        p.lineTo(x1 - br_x, y0)
    if br_x > 1e-4 or br_y > 1e-4:
        p.cubicTo(x1 - br_x * (1.0 - k), y0, x1, y0 + br_y * (1.0 - k), x1, y0 + br_y)
    if y1 - tr_y > y0 + br_y + 1e-4:
        p.lineTo(x1, y1 - tr_y)
    if tr_x > 1e-4 or tr_y > 1e-4:
        p.cubicTo(x1, y1 - tr_y * (1.0 - k), x1 - tr_x * (1.0 - k), y1, x1 - tr_x, y1)
    if x0 + tl_x < x1 - tr_x - 1e-4:
        p.lineTo(x0 + tl_x, y1)
    if tl_x > 1e-4 or tl_y > 1e-4:
        p.cubicTo(x0 + tl_x * (1.0 - k), y1, x0, y1 - tl_y * (1.0 - k), x0, y1 - tl_y)
    if y0 + bl_y < y1 - tl_y - 1e-4:
        p.lineTo(x0, y0 + bl_y)
    if bl_x > 1e-4 or bl_y > 1e-4:
        p.cubicTo(x0, y0 + bl_y * (1.0 - k), x0 + bl_x * (1.0 - k), y0, x0 + bl_x, y0)
    p.close()
    return p


def oval_ring(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    sv: float,
    sh: float,
    rx: float | None = None,
    ry: float | None = None,
    k: float = 0.68,
    inner_k: float = 0.64,
) -> pathops.Path:
    w = x1 - x0
    h = y1 - y0
    if rx is None:
        rx = w * 0.42
    if ry is None:
        ry = min(h * 0.36, rx * 1.15)
    outer = squircle(x0, y0, x1, y1, rx=rx, ry=ry, k=k)
    irx = max(rx - sv * 0.96, 14.0)
    iry = max(ry - sh * 0.96, 14.0)
    inner = squircle(x0 + sv, y0 + sh, x1 - sv, y1 - sh, rx=irx, ry=iry, k=inner_k)
    return diff(outer, inner)


def circle(cx: float, cy: float, r: float, k: float = 0.55228475) -> pathops.Path:
    return squircle(cx - r, cy - r, cx + r, cy + r, rx=r, ry=r, k=k)


def dot(cx: float, cy: float, size: float) -> pathops.Path:
    """Carbon Mono signature crisp square-cut industrial dot (tiny micro-chamfer for optical crispness)."""
    r = size * 0.48
    c = r * 0.14  # Crisp subtle architectural chamfer
    return polygon([
        (cx - r + c, cy - r),
        (cx + r - c, cy - r),
        (cx + r, cy - r + c),
        (cx + r, cy + r - c),
        (cx + r - c, cy + r),
        (cx - r + c, cy + r),
        (cx - r, cy + r - c),
        (cx - r, cy - r + c),
    ])


def stroke_aniso(
    centerline: pathops.Path,
    sv: float,
    sh: float,
    cap: pathops.LineCap = pathops.LineCap.BUTT_CAP,
    join: pathops.LineJoin = pathops.LineJoin.ROUND_JOIN,
    miter_limit: float = 4.0,
) -> pathops.Path:
    if len(centerline.verbs) == 0:
        return new_path()
    ratio = sv / sh
    work = centerline.transform(1.0, 0.0, 0.0, ratio, 0.0, 0.0)
    work.stroke(sv, cap, join, miter_limit)
    work.convertConicsToQuads()
    work = work.transform(1.0, 0.0, 0.0, 1.0 / ratio, 0.0, 0.0)
    return pathops.simplify(work, fix_winding=True)


def stroke_mono(
    centerline: pathops.Path,
    width: float,
    cap: pathops.LineCap = pathops.LineCap.BUTT_CAP,
    join: pathops.LineJoin = pathops.LineJoin.MITER_JOIN,
    miter_limit: float = 4.0,
) -> pathops.Path:
    if len(centerline.verbs) == 0:
        return new_path()
    work = pathops.Path()
    centerline.draw(work.getPen())
    work.stroke(width, cap, join, miter_limit)
    work.convertConicsToQuads()
    return pathops.simplify(work, fix_winding=True)


def cubic_chain(start: Point, segments: Sequence[tuple[Point, Point, Point]]) -> pathops.Path:
    p = pathops.Path()
    p.moveTo(*start)
    for c1, c2, end in segments:
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], end[0], end[1])
    return p


def polyline(pts: Sequence[Point], close: bool = False) -> pathops.Path:
    p = pathops.Path()
    if not pts:
        return p
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    if close:
        p.close()
    return p


def arch_top_right(
    x_left: float,
    x_right: float,
    y_bot: float,
    y_top: float,
    sv: float,
    sh: float,
    rx: float,
    ry: float,
    k: float = 0.68,
    join_drop: float = 44.0,
) -> pathops.Path:
    """Taut industrial shoulder arch for Carbon Mono (n, h, m, r)."""
    outer = squircle(
        x_left, y_bot, x_right, y_top,
        rx=rx, ry=ry, k=k,
        r_bl=(0, 0), r_br=(0, 0),
        r_tl=(rx * 0.88, ry * 0.94),
        r_tr=(rx, ry),
    )
    irx = max(rx - sv * 0.95, 14.0)
    iry = max(ry - sh * 0.95, 14.0)
    inner = squircle(
        x_left + sv, y_bot - 40.0, x_right - sv, y_top - sh,
        rx=irx, ry=iry, k=k * 0.94,
        r_bl=(0, 0), r_br=(0, 0),
        r_tl=(irx * 0.88, iry * 0.94),
        r_tr=(irx, iry),
    )
    arch = diff(outer, inner)
    cut_left = rect(x_left - 20.0, y_bot - 50.0, x_left + sv * 0.92, y_top - ry - join_drop)
    return diff(arch, cut_left)
