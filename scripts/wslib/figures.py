"""Deterministic, answer-neutral figure primitives (inline SVG / HTML).

Every figure is drawn from validated parameters, in one ink, with one neutral
shading tone. Colour can never encode correctness, so a test-wise learner
cannot read the key off the styling. Units are millimetres throughout.

Public API
    render_figure(fig, base_dir=None) -> str   HTML/SVG fragment
    validate_figure(fig) -> list[str]           human-readable problems ([] = ok)
    figure_facts(fig) -> dict                   computed facts for the oracle
    FIGURE_TYPES                                the supported type names
"""
from __future__ import annotations

import base64
import html
import math
import mimetypes
from fractions import Fraction
from pathlib import Path

from . import oracle

INK = "#183042"
SHADE = "#B9C6CE"
PANEL = "#F5F5F0"
LIGHT = "#9AAAB4"
FONT = "Arial, 'Segoe UI', 'Nirmala UI', 'Noto Sans', sans-serif"

FIGURE_TYPES = (
    "number_line", "fraction_bar", "fraction_circle", "grid", "base_ten", "ten_frame",
    "clock", "path", "polygon", "angle", "bar_chart", "pictograph", "tally", "table",
    "image", "blank", "shapes_row", "money", "ruler",
)
_COLOUR_KEYS = {"color", "colour", "fill", "stroke", "colors", "colours", "palette"}


class FigureError(ValueError):
    pass


# ----------------------------------------------------------------- helpers
def _esc(s) -> str:
    return html.escape(str(s), quote=True)


def _num(v, name="value") -> Fraction:
    f = oracle.parse_value(v) if not isinstance(v, (int, float, Fraction)) else oracle._to_fraction(v)
    if f is None:
        raise FigureError(f"{name} must be a number, got {v!r}")
    return f


def _f(x) -> str:
    """Compact float formatting for SVG attributes."""
    return f"{float(x):.2f}".rstrip("0").rstrip(".")


def _svg(w, h, body: str) -> str:
    return (
        f'<svg class="fig" xmlns="http://www.w3.org/2000/svg" width="{_f(w)}mm" height="{_f(h)}mm" '
        f'viewBox="0 0 {_f(w)} {_f(h)}" role="img" font-family="{FONT}" fill="{INK}" stroke="{INK}" '
        f'stroke-width="0.5" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    )


def _text(x, y, s, size=4.0, anchor="middle", weight="normal", baseline="middle") -> str:
    return (
        f'<text x="{_f(x)}" y="{_f(y)}" font-size="{_f(size)}" text-anchor="{anchor}" '
        f'dominant-baseline="{baseline}" font-weight="{weight}" stroke="none">{_esc(s)}</text>'
    )


def _line(x1, y1, x2, y2, w=0.5, dash=None) -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" stroke-width="{_f(w)}"{d}/>'


def _rect(x, y, w, h, fill="none", sw=0.5) -> str:
    return f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="{fill}" stroke-width="{_f(sw)}"/>'


def _circle(cx, cy, r, fill="none", sw=0.5) -> str:
    return f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}" fill="{fill}" stroke-width="{_f(sw)}"/>'


def _dot(cx, cy, r=1.1) -> str:
    return f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}" fill="{INK}" stroke="none"/>'


def _arrowhead(x, y, angle_deg, size=2.4) -> str:
    a = math.radians(angle_deg)
    p1 = (x - size * math.cos(a - 0.45), y - size * math.sin(a - 0.45))
    p2 = (x - size * math.cos(a + 0.45), y - size * math.sin(a + 0.45))
    return (
        f'<polygon points="{_f(x)},{_f(y)} {_f(p1[0])},{_f(p1[1])} {_f(p2[0])},{_f(p2[1])}" '
        f'fill="{INK}" stroke="none"/>'
    )


def _fmt(v: Fraction, fmt="auto") -> str:
    try:
        return oracle.format_value(v, fmt)
    except oracle.OracleError:
        return oracle.format_value(v, "auto")


def _shaded_set(shaded, parts: int) -> set[int]:
    if shaded is None:
        return set()
    if isinstance(shaded, bool):
        raise FigureError("shaded must be a count or a list of indices")
    if isinstance(shaded, int):
        if shaded < 0 or shaded > parts:
            raise FigureError(f"shaded count {shaded} exceeds parts {parts}")
        return set(range(shaded))
    if isinstance(shaded, (list, tuple)):
        out = set()
        for i in shaded:
            if not isinstance(i, int) or i < 0 or i >= parts:
                raise FigureError(f"shaded index {i!r} outside 0..{parts - 1}")
            out.add(i)
        return out
    raise FigureError("shaded must be a count or a list of indices")


# ----------------------------------------------------------------- figures
def fig_number_line(p: dict):
    lo, hi = _num(p.get("min", 0), "min"), _num(p.get("max", 10), "max")
    step = _num(p.get("step", 1), "step")
    if hi <= lo or step <= 0:
        raise FigureError("number_line needs max > min and step > 0")
    n_ticks = int((hi - lo) / step)
    if n_ticks > 200:
        raise FigureError("number_line has more than 200 ticks")
    w = float(p.get("width_mm", 120))
    pad = 10.0
    fmt = p.get("label_format", "auto")
    has_jumps = bool(p.get("jumps"))
    pts = p.get("points") or []
    labels_above = any(pt.get("label") and pt.get("position", "above") == "above" for pt in pts)
    top = 6 + (10 if has_jumps else 0) + (6 if labels_above else 0)
    y = top + 4
    h = y + 12
    span = w - 2 * pad
    X = lambda v: pad + float((Fraction(v) - lo) / (hi - lo)) * span
    body = []
    if p.get("arrows", True):
        body.append(_line(pad - 6, y, w - pad + 6, y, 0.6))
        body.append(_arrowhead(w - pad + 6.5, y, 0))
        body.append(_arrowhead(pad - 6.5, y, 180))
    else:
        body.append(_line(pad, y, w - pad, y, 0.6))
    for band in p.get("shade") or []:
        a, b = _num(band.get("from"), "shade.from"), _num(band.get("to"), "shade.to")
        body.append(f'<rect x="{_f(X(min(a, b)))}" y="{_f(y - 1.6)}" width="{_f(abs(X(b) - X(a)))}" height="3.2" fill="{SHADE}" stroke="none"/>')
    labels = p.get("labels", "all")
    minor = int(p.get("minor", 0) or 0)
    for i in range(n_ticks + 1):
        v = lo + i * step
        x = X(v)
        body.append(_line(x, y - 2.2, x, y + 2.2, 0.5))
        show = (
            labels == "all"
            or (labels == "ends" and i in (0, n_ticks))
            or (isinstance(labels, list) and any(Fraction(_num(l)) == v for l in labels))
            or (isinstance(labels, str) and labels.startswith("every:") and i % max(1, int(labels[6:])) == 0)
        )
        if show:
            body.append(_text(x, y + 6.5, _fmt(v, fmt), 3.6))
        if minor and i < n_ticks:
            for k in range(1, minor + 1):
                mx = X(v + step * Fraction(k, minor + 1))
                body.append(_line(mx, y - 1.2, mx, y + 1.2, 0.35))
    for j in p.get("jumps") or []:
        a, b = _num(j.get("from"), "jump.from"), _num(j.get("to"), "jump.to")
        xa, xb = X(a), X(b)
        peak = y - 9
        body.append(f'<path d="M {_f(xa)} {_f(y - 2.6)} Q {_f((xa + xb) / 2)} {_f(peak - 4)} {_f(xb)} {_f(y - 2.6)}" fill="none" stroke-width="0.5"/>')
        body.append(_arrowhead(xb, y - 2.6, 68 if xb > xa else 112, 2))
        if j.get("label"):
            body.append(_text((xa + xb) / 2, peak - 4.5, j["label"], 3.4, baseline="auto"))
    for pt in pts:
        v = _num(pt.get("value"), "point.value")
        x = X(v)
        style = pt.get("style", "dot")
        if style == "open":
            body.append(_circle(x, y, 1.3, fill="white", sw=0.6))
        elif style == "cross":
            body.append(_line(x - 1.5, y - 1.5, x + 1.5, y + 1.5, 0.7) + _line(x - 1.5, y + 1.5, x + 1.5, y - 1.5, 0.7))
        elif style == "arrow":
            body.append(_line(x, y - 9, x, y - 3.2, 0.6) + _arrowhead(x, y - 3, 90, 2))
        else:
            body.append(_dot(x, y, 1.3))
        if pt.get("label"):
            if pt.get("position", "above") == "above":
                body.append(_text(x, y - 5.5, pt["label"], 3.8, weight="bold"))
            else:
                body.append(_text(x, y + 12.5, pt["label"], 3.8, weight="bold"))
                h = max(h, y + 16)
    return w, h, "".join(body)


def _bar_spec(b: dict):
    parts = b.get("parts")
    cuts = b.get("cuts")
    if cuts is not None:
        cuts = sorted(Fraction(_num(c, "cut")) for c in cuts)
        if any(c <= 0 or c >= 1 for c in cuts):
            raise FigureError("cuts must lie strictly between 0 and 1")
        edges = [Fraction(0)] + cuts + [Fraction(1)]
        parts = len(edges) - 1
    else:
        if not isinstance(parts, int) or parts < 1 or parts > 48:
            raise FigureError("parts must be an integer from 1 to 48")
        edges = [Fraction(i, parts) for i in range(parts + 1)]
    shaded = _shaded_set(b.get("shaded"), parts)
    return parts, edges, shaded


def fig_fraction_bar(p: dict):
    bars = p.get("bars") or [p]
    if len(bars) > 8:
        raise FigureError("at most 8 bars")
    w = float(p.get("width_mm", 80))
    bh = float(p.get("bar_height_mm", 12))
    label_w = 14 if any(b.get("label") for b in bars) else 0
    gap = 5
    h = len(bars) * (bh + gap) - gap + 2
    body = []
    for i, b in enumerate(bars):
        parts, edges, shaded = _bar_spec(b)
        y = 1 + i * (bh + gap)
        x0 = label_w
        bw = w - label_w - 1
        for k in range(parts):
            xa, xb = x0 + float(edges[k]) * bw, x0 + float(edges[k + 1]) * bw
            body.append(_rect(xa, y, xb - xa, bh, fill=SHADE if k in shaded else "white", sw=0.6))
        if b.get("label"):
            body.append(_text(0, y + bh / 2, b["label"], 3.8, anchor="start"))
    return w, h, "".join(body)


def fig_fraction_circle(p: dict):
    circles = p.get("circles") or [p]
    if len(circles) > 6:
        raise FigureError("at most 6 circles")
    d = float(p.get("diameter_mm", 30))
    gap = 6
    w = len(circles) * (d + gap) - gap + 2
    h = d + 2 + (6 if any(c.get("label") for c in circles) else 0)
    body = []
    for i, c in enumerate(circles):
        parts, edges, shaded = _bar_spec(c)
        cx, cy, r = 1 + i * (d + gap) + d / 2, 1 + d / 2, d / 2
        if parts == 1:
            body.append(_circle(cx, cy, r, fill=SHADE if 0 in shaded else "white", sw=0.6))
        else:
            for k in range(parts):
                a0 = -math.pi / 2 + 2 * math.pi * float(edges[k])
                a1 = -math.pi / 2 + 2 * math.pi * float(edges[k + 1])
                large = 1 if (a1 - a0) > math.pi else 0
                x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
                x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
                body.append(
                    f'<path d="M {_f(cx)} {_f(cy)} L {_f(x0)} {_f(y0)} A {_f(r)} {_f(r)} 0 {large} 1 {_f(x1)} {_f(y1)} Z" '
                    f'fill="{SHADE if k in shaded else "white"}" stroke-width="0.6"/>'
                )
        if c.get("label"):
            body.append(_text(cx, d + 5, c["label"], 3.8))
    return w, h, "".join(body)


def fig_grid(p: dict):
    rows, cols = int(p.get("rows", 1)), int(p.get("cols", 1))
    if not (1 <= rows <= 30 and 1 <= cols <= 30):
        raise FigureError("grid rows/cols must be 1..30")
    cell = float(p.get("cell_mm", 8))
    style = p.get("style", "squares")
    shaded = p.get("shaded")
    shaded_cells = set()
    if isinstance(shaded, int):
        if shaded > rows * cols:
            raise FigureError("shaded count exceeds cells")
        shaded_cells = {(i // cols, i % cols) for i in range(shaded)}
    elif isinstance(shaded, list):
        for rc in shaded:
            if not (isinstance(rc, list) and len(rc) == 2 and 0 <= rc[0] < rows and 0 <= rc[1] < cols):
                raise FigureError(f"shaded cell {rc!r} outside the grid")
            shaded_cells.add((rc[0], rc[1]))
    texts = {}
    for c in p.get("cells") or []:
        if not (isinstance(c, list) and len(c) == 3):
            raise FigureError("cells entries are [row, col, text]")
        texts[(c[0], c[1])] = c[2]
    numbers = bool(p.get("numbers", False))
    start = int(p.get("start", 1))
    w, h = cols * cell + 1, rows * cell + 1
    body = []
    for r in range(rows):
        for c in range(cols):
            x, y = 0.5 + c * cell, 0.5 + r * cell
            fill = SHADE if (r, c) in shaded_cells else "white"
            if style == "dots":
                body.append(_dot(x + cell / 2, y + cell / 2, cell * 0.16))
            else:
                body.append(_rect(x, y, cell, cell, fill=fill, sw=0.45))
            t = texts.get((r, c))
            if t is None and numbers:
                t = str(start + r * cols + c)
            if t is not None:
                body.append(_text(x + cell / 2, y + cell / 2, t, min(4.2, cell * 0.42)))
    return w, h, "".join(body)


def fig_base_ten(p: dict):
    H, T, O = int(p.get("hundreds", 0)), int(p.get("tens", 0)), int(p.get("ones", 0))
    if min(H, T, O) < 0 or H > 9 or T > 19 or O > 19:
        raise FigureError("base_ten supports up to 9 hundreds, 19 tens, 19 ones")
    u = float(p.get("unit_mm", 2.6))
    gap = 4
    x = 1.0
    body = []
    for _ in range(H):
        body.append(_rect(x, 1, 10 * u, 10 * u, fill=SHADE, sw=0.5))
        for k in range(1, 10):
            body.append(_line(x + k * u, 1, x + k * u, 1 + 10 * u, 0.25))
            body.append(_line(x, 1 + k * u, x + 10 * u, 1 + k * u, 0.25))
        x += 10 * u + gap
    for i in range(T):
        body.append(_rect(x, 1, u, 10 * u, fill=SHADE, sw=0.5))
        for k in range(1, 10):
            body.append(_line(x, 1 + k * u, x + u, 1 + k * u, 0.25))
        x += u + 2
    if T:
        x += gap - 2
    for i in range(O):
        row, col = divmod(i, 5)
        body.append(_rect(x + col * (u + 1), 1 + row * (u + 1), u, u, fill=SHADE, sw=0.5))
    x += 5 * (u + 1)
    return max(x, 12), 10 * u + 2, "".join(body)


def fig_ten_frame(p: dict):
    frames = int(p.get("frames", 1))
    filled = int(p.get("filled", 0))
    if not (1 <= frames <= 4) or filled < 0 or filled > 10 * frames:
        raise FigureError("ten_frame: 1..4 frames, filled within capacity")
    cell = float(p.get("cell_mm", 9))
    gap = 6
    w = frames * (5 * cell + gap) - gap + 1
    h = 2 * cell + 1
    body = []
    n = 0
    for f in range(frames):
        ox = 0.5 + f * (5 * cell + gap)
        for r in range(2):
            for c in range(5):
                x, y = ox + c * cell, 0.5 + r * cell
                body.append(_rect(x, y, cell, cell, fill="white", sw=0.5))
                if n < filled:
                    body.append(_dot(x + cell / 2, y + cell / 2, cell * 0.3))
                n += 1
    return w, h, "".join(body)


def fig_clock(p: dict):
    size = float(p.get("size_mm", 40))
    hour, minute = p.get("hour"), p.get("minute", 0)
    hands = p.get("hands", True)
    if hands:
        if not (isinstance(hour, int) and 1 <= hour <= 12) or not (isinstance(minute, int) and 0 <= minute < 60):
            raise FigureError("clock needs hour 1..12 and minute 0..59 when hands are shown")
    cx = cy = r = size / 2
    body = [_circle(cx, cy, r - 0.6, fill="white", sw=0.7)]
    for i in range(60):
        a = math.radians(i * 6 - 90)
        inner = r - (3.2 if i % 5 == 0 else 1.6)
        body.append(_line(cx + inner * math.cos(a), cy + inner * math.sin(a), cx + (r - 1) * math.cos(a), cy + (r - 1) * math.sin(a), 0.6 if i % 5 == 0 else 0.3))
    if p.get("numbers", True):
        for n in range(1, 13):
            a = math.radians(n * 30 - 90)
            body.append(_text(cx + (r - 6.5) * math.cos(a), cy + (r - 6.5) * math.sin(a), str(n), size * 0.09, weight="bold"))
    if hands:
        ma = math.radians(minute * 6 - 90)
        ha = math.radians((hour % 12) * 30 + minute * 0.5 - 90)
        body.append(_line(cx, cy, cx + (r * 0.5) * math.cos(ha), cy + (r * 0.5) * math.sin(ha), 1.6))
        body.append(_line(cx, cy, cx + (r * 0.75) * math.cos(ma), cy + (r * 0.75) * math.sin(ma), 1.0))
    body.append(_dot(cx, cy, 1.2))
    return size, size, "".join(body)


def _norm_pt(v, name):
    if not (isinstance(v, (list, tuple)) and len(v) == 2):
        raise FigureError(f"{name} must be [x, y]")
    x, y = float(_num(v[0], name)), float(_num(v[1], name))
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise FigureError(f"{name} must lie inside the unit box [0,1]")
    return x, y


def fig_path(p: dict):
    """Geometry paths in the style of the DI kit: segment, ray, line, bent, curve, polyline."""
    kind = p.get("kind", "segment")
    kinds = ("segment", "ray", "ray_reverse", "line", "bent", "curve", "polyline")
    if kind not in kinds:
        raise FigureError(f"path.kind must be one of {kinds}")
    w = float(p.get("width_mm", 60))
    h = w * 0.6
    pad = 4
    X = lambda u: pad + u * (w - 2 * pad)
    Y = lambda v: pad + (1 - v) * (h - 2 * pad)
    body = []
    labels = p.get("labels") or []
    dots = p.get("dots", True)
    if kind == "polyline":
        pts = [_norm_pt(q, "points") for q in (p.get("points") or [])]
        if len(pts) < 2:
            raise FigureError("polyline needs at least 2 points")
        d = " ".join(f"{'M' if i == 0 else 'L'} {_f(X(x))} {_f(Y(y))}" for i, (x, y) in enumerate(pts))
        if p.get("closed"):
            d += " Z"
        body.append(f'<path d="{d}" fill="none" stroke-width="0.9"/>')
        if dots:
            body += [_dot(X(x), Y(y), 1.1) for x, y in pts]
        for (x, y), lab in zip(pts, labels):
            body.append(_text(X(x), Y(y) - 4, lab, 4.2, weight="bold"))
        return w, h, "".join(body)
    ax, ay = _norm_pt(p.get("a", [0.2, 0.5]), "a")
    bx, by = _norm_pt(p.get("b", [0.8, 0.5]), "b")
    if (ax, ay) == (bx, by):
        raise FigureError("a and b must be distinct")
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux  # unit normal
    bend = float(p.get("bend", 0.28))
    if kind in ("bent", "curve"):
        mx, my = (ax + bx) / 2 + nx * bend * length, (ay + by) / 2 + ny * bend * length
        if kind == "bent":
            d = f"M {_f(X(ax))} {_f(Y(ay))} L {_f(X(mx))} {_f(Y(my))} L {_f(X(bx))} {_f(Y(by))}"
        else:
            cx_, cy_ = (ax + bx) / 2 + nx * 2 * bend * length, (ay + by) / 2 + ny * 2 * bend * length
            d = f"M {_f(X(ax))} {_f(Y(ay))} Q {_f(X(cx_))} {_f(Y(cy_))} {_f(X(bx))} {_f(Y(by))}"
        body.append(f'<path d="{d}" fill="none" stroke-width="0.9"/>')
    else:
        ext = 0.14
        sx, sy = ax, ay
        ex, ey = bx, by
        if kind in ("line", "ray_reverse"):
            sx, sy = ax - ux * ext, ay - uy * ext
        if kind in ("line", "ray"):
            ex, ey = bx + ux * ext, by + uy * ext
        body.append(_line(X(sx), Y(sy), X(ex), Y(ey), 0.9))
        ang = math.degrees(math.atan2(-(uy), ux))  # svg y is down
        if kind in ("line", "ray"):
            body.append(_arrowhead(X(ex), Y(ey), ang, 2.6))
        if kind in ("line", "ray_reverse"):
            body.append(_arrowhead(X(sx), Y(sy), ang + 180, 2.6))
    if dots:
        body.append(_dot(X(ax), Y(ay), 1.2))
        body.append(_dot(X(bx), Y(by), 1.2))
    lab_off = 5.5
    for (x, y), lab in zip([(ax, ay), (bx, by)], labels):
        if lab:
            body.append(_text(X(x) + nx * lab_off * (-1 if ny < 0 else 1), Y(y) - abs(ny) * lab_off - (lab_off if abs(ny) < 0.3 else 0) * 0.7, lab, 4.2, weight="bold"))
    internal = p.get("internal")
    if internal:
        t = float(_num(internal.get("t", 0.5), "internal.t"))
        if not (0 < t < 1):
            raise FigureError("internal.t must be strictly between 0 and 1")
        ix, iy = ax + dx * t, ay + dy * t
        if kind in ("bent", "curve"):
            raise FigureError("internal points are only supported on straight kinds")
        body.append(_dot(X(ix), Y(iy), 1.2))
        if internal.get("label"):
            body.append(_text(X(ix), Y(iy) + 6, internal["label"], 4.2, weight="bold"))
    return w, h, "".join(body)


def fig_polygon(p: dict):
    w = float(p.get("width_mm", 50))
    pad = 8
    reg = p.get("regular")
    if reg:
        n = int(reg.get("sides", 4))
        if not (3 <= n <= 12):
            raise FigureError("regular polygon sides must be 3..12")
        rot = math.radians(float(reg.get("rotation_deg", -90 if n % 2 else -90 + 180 / n)))
        pts = [(0.5 + 0.5 * math.cos(rot + 2 * math.pi * k / n), 0.5 + 0.5 * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]
        pts = [(x, 1 - y) for x, y in pts]
    else:
        pts = [_norm_pt(q, "points") for q in (p.get("points") or [])]
        if len(pts) < 3:
            raise FigureError("polygon needs at least 3 points or a regular spec")
    h = float(p.get("height_mm", w))
    X = lambda u: pad + u * (w - 2 * pad)
    Y = lambda v: pad + (1 - v) * (h - 2 * pad)
    d = " ".join(f"{'M' if i == 0 else 'L'} {_f(X(x))} {_f(Y(y))}" for i, (x, y) in enumerate(pts)) + " Z"
    body = [f'<path d="{d}" fill="{SHADE if p.get("shaded") else "white"}" stroke-width="0.8"/>']
    cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    for (x, y), lab in zip(pts, p.get("labels") or []):
        vx, vy = x - cx, y - cy
        L = math.hypot(vx, vy) or 1
        body.append(_text(X(x) + vx / L * 4, Y(y) - vy / L * 4, lab, 4.2, weight="bold"))
    for i, lab in enumerate(p.get("side_labels") or []):
        if not lab:
            continue
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        vx, vy = mx - cx, my - cy
        L = math.hypot(vx, vy) or 1
        body.append(_text(X(mx) + vx / L * 5, Y(my) - vy / L * 5, lab, 3.6))
    for vi in p.get("right_angle_marks") or []:
        (x0, y0), (x1, y1), (x2, y2) = pts[vi - 1], pts[vi], pts[(vi + 1) % len(pts)]
        s = 3.0
        u1 = (X(x0) - X(x1), Y(y0) - Y(y1))
        u2 = (X(x2) - X(x1), Y(y2) - Y(y1))
        l1, l2 = math.hypot(*u1) or 1, math.hypot(*u2) or 1
        a = (X(x1) + u1[0] / l1 * s, Y(y1) + u1[1] / l1 * s)
        b = (a[0] + u2[0] / l2 * s, a[1] + u2[1] / l2 * s)
        c = (X(x1) + u2[0] / l2 * s, Y(y1) + u2[1] / l2 * s)
        body.append(f'<path d="M {_f(a[0])} {_f(a[1])} L {_f(b[0])} {_f(b[1])} L {_f(c[0])} {_f(c[1])}" fill="none" stroke-width="0.5"/>')
    return w, h, "".join(body)


def fig_angle(p: dict):
    deg = float(_num(p.get("degrees", 60), "degrees"))
    if not (0 < deg < 360):
        raise FigureError("degrees must be between 0 and 360")
    arm = float(p.get("arm_mm", 30))
    rot = float(p.get("rotation_deg", 0))
    labels = p.get("labels") or []
    a0 = math.radians(-rot)
    a1 = math.radians(-rot - deg)
    # size the canvas to what is actually drawn: vertex, arm ends, arc, labels
    pad = 9
    ends = [(arm * math.cos(a0), arm * math.sin(a0)), (arm * math.cos(a1), arm * math.sin(a1)), (0.0, 0.0)]
    steps = max(2, int(deg // 10))
    ends += [(12 * math.cos(a0 - k * (math.radians(deg) / steps)), 12 * math.sin(a0 - k * (math.radians(deg) / steps))) for k in range(steps + 1)]
    xs, ys = [e[0] for e in ends], [e[1] for e in ends]
    w = (max(xs) - min(xs)) + 2 * pad
    h = (max(ys) - min(ys)) + 2 * pad
    cx, cy = pad - min(xs), pad - min(ys)
    P = lambda a, r: (cx + r * math.cos(a), cy + r * math.sin(a))
    x1, y1 = P(a0, arm)
    x2, y2 = P(a1, arm)
    body = [_line(cx, cy, x1, y1, 0.9), _line(cx, cy, x2, y2, 0.9), _dot(cx, cy, 1.2)]
    if p.get("arc", True):
        r = 7 if deg != 90 or not p.get("square_mark", True) else 0
        if deg == 90 and p.get("square_mark", True):
            s = 4
            q1, q2 = P(a0, s), P(a1, s)
            q3 = (q1[0] + q2[0] - cx, q1[1] + q2[1] - cy)
            body.append(f'<path d="M {_f(q1[0])} {_f(q1[1])} L {_f(q3[0])} {_f(q3[1])} L {_f(q2[0])} {_f(q2[1])}" fill="none" stroke-width="0.5"/>')
        else:
            large = 1 if deg > 180 else 0
            s1, s2 = P(a0, r), P(a1, r)
            body.append(f'<path d="M {_f(s1[0])} {_f(s1[1])} A {r} {r} 0 {large} 0 {_f(s2[0])} {_f(s2[1])}" fill="none" stroke-width="0.5"/>')
    if p.get("measure_label"):
        mid = (a0 + a1) / 2
        mx, my = P(mid, 12)
        body.append(_text(mx, my, p["measure_label"], 3.8))
    names = list(labels) + [None] * 3
    for (x, y), lab in zip([(x1, y1), (cx, cy), (x2, y2)], names[:3]):
        if lab:
            vx, vy = x - cx, y - cy
            L = math.hypot(vx, vy)
            if L == 0:
                body.append(_text(cx - 4 * math.cos((a0 + a1) / 2), cy - 4 * math.sin((a0 + a1) / 2) + 1, lab, 4.2, weight="bold"))
            else:
                body.append(_text(x + vx / L * 4.5, y + vy / L * 4.5, lab, 4.2, weight="bold"))
    return w, h, "".join(body)


def fig_bar_chart(p: dict):
    cats = p.get("categories") or []
    vals = p.get("values")
    if not cats or len(cats) > 12:
        raise FigureError("bar_chart needs 1..12 categories")
    if vals is not None and len(vals) != len(cats):
        raise FigureError("values must match categories")
    nums = [float(_num(v, "value")) for v in vals] if vals is not None else []
    y_max = float(_num(p.get("y_max", max(nums) if nums else 10), "y_max"))
    y_step = float(_num(p.get("y_step", max(1, round(y_max / 5))), "y_step"))
    if y_max <= 0 or y_step <= 0 or y_max / y_step > 40:
        raise FigureError("bar_chart axis: y_max > 0, y_step > 0, at most 40 gridlines")
    w, h = float(p.get("width_mm", 100)), float(p.get("height_mm", 60))
    left, bottom, top, right = 16, 14, 4, 4
    pw, ph = w - left - right, h - bottom - top
    body = [_line(left, top, left, top + ph, 0.6), _line(left, top + ph, left + pw, top + ph, 0.6)]
    k = 0.0
    while k <= y_max + 1e-9:
        y = top + ph - (k / y_max) * ph
        body.append(_line(left, y, left + pw, y, 0.2, dash="1 1"))
        body.append(_text(left - 2, y, _fmt(Fraction(str(k)).limit_denominator(1000)), 3.2, anchor="end"))
        k += y_step
    n = len(cats)
    slot = pw / n
    bw = slot * 0.6
    for i, c in enumerate(cats):
        x = left + i * slot + (slot - bw) / 2
        if nums:
            bh = (nums[i] / y_max) * ph
            body.append(_rect(x, top + ph - bh, bw, bh, fill=SHADE, sw=0.6))
        body.append(_text(x + bw / 2, top + ph + 4.5, c, 3.4))
    if p.get("y_label"):
        body.append(f'<text transform="translate(4,{_f(top + ph / 2)}) rotate(-90)" font-size="3.4" text-anchor="middle" stroke="none">{_esc(p["y_label"])}</text>')
    if p.get("x_label"):
        body.append(_text(left + pw / 2, h - 2, p["x_label"], 3.4))
    return w, h, "".join(body)


def _glyph(kind: str, cx: float, cy: float, s: float, fill: str) -> str:
    if kind == "circle":
        return _circle(cx, cy, s / 2, fill=fill, sw=0.6)
    if kind == "square":
        return _rect(cx - s / 2, cy - s / 2, s, s, fill=fill, sw=0.6)
    if kind == "rectangle":
        return _rect(cx - s / 2, cy - s / 3.2, s, s / 1.6, fill=fill, sw=0.6)
    if kind == "oval":
        return f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(s / 2)}" ry="{_f(s / 3.2)}" fill="{fill}" stroke-width="0.6"/>'
    if kind == "semicircle":
        return f'<path d="M {_f(cx - s / 2)} {_f(cy + s / 4)} A {_f(s / 2)} {_f(s / 2)} 0 0 1 {_f(cx + s / 2)} {_f(cy + s / 4)} Z" fill="{fill}" stroke-width="0.6"/>'
    if kind == "rhombus":
        pts = [(cx, cy - s / 2), (cx + s / 2.6, cy), (cx, cy + s / 2), (cx - s / 2.6, cy)]
    elif kind == "star":
        pts = []
        for k in range(10):
            r = s / 2 if k % 2 == 0 else s / 4.6
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    elif kind == "heart":
        return (
            f'<path d="M {_f(cx)} {_f(cy + s * 0.42)} C {_f(cx - s * 0.9)} {_f(cy - s * 0.25)} {_f(cx - s * 0.35)} {_f(cy - s * 0.65)} {_f(cx)} {_f(cy - s * 0.2)} '
            f'C {_f(cx + s * 0.35)} {_f(cy - s * 0.65)} {_f(cx + s * 0.9)} {_f(cy - s * 0.25)} {_f(cx)} {_f(cy + s * 0.42)} Z" fill="{fill}" stroke-width="0.6"/>'
        )
    else:
        sides = {"triangle": 3, "pentagon": 5, "hexagon": 6, "octagon": 8}.get(kind)
        if not sides:
            raise FigureError(f"unknown shape kind {kind!r}")
        rot = -math.pi / 2 if sides % 2 else -math.pi / 2 + math.pi / sides
        pts = [(cx + s / 2 * math.cos(rot + 2 * math.pi * k / sides), cy + s / 2 * math.sin(rot + 2 * math.pi * k / sides)) for k in range(sides)]
    return f'<polygon points="{" ".join(f"{_f(x)},{_f(y)}" for x, y in pts)}" fill="{fill}" stroke-width="0.6"/>'


def fig_shapes_row(p: dict):
    items = []
    for s in p.get("shapes") or []:
        n = int(s.get("count", 1))
        if n < 1 or n > 30:
            raise FigureError("shape count must be 1..30")
        items += [s] * n
    if not items:
        raise FigureError("shapes_row needs shapes")
    if len(items) > 30:
        raise FigureError("at most 30 shapes in a row")
    per_row = int(p.get("per_row", 10))
    size = float(p.get("size_mm", 12))
    gap = float(p.get("gap_mm", 5))
    has_labels = any(s.get("label") for s in items)
    rows = math.ceil(len(items) / per_row)
    row_h = size + gap + (5 if has_labels else 0)
    w = min(len(items), per_row) * (size + gap) - gap + 2
    h = rows * row_h - gap + 2
    body = []
    for i, s in enumerate(items):
        r, c = divmod(i, per_row)
        cx, cy = 1 + c * (size + gap) + size / 2, 1 + r * row_h + size / 2
        body.append(_glyph(s.get("kind", "circle"), cx, cy, size, SHADE if s.get("shaded") else "white"))
        if s.get("label"):
            body.append(_text(cx, cy + size / 2 + 3.5, s["label"], 3.4))
    return w, h, "".join(body)


def fig_money(p: dict):
    items = p.get("items") or []
    if not items or len(items) > 20:
        raise FigureError("money needs 1..20 items")
    gap = 4
    x = 1.0
    body = []
    h = 20
    for it in items:
        kind = it.get("kind", "coin")
        val = it.get("value")
        if val is None:
            raise FigureError("money items need a value")
        label = f"₹{val}"
        if kind == "note":
            body.append(_rect(x, 3, 28, 14, fill=PANEL, sw=0.6))
            body.append(_text(x + 14, 10, label, 4.2, weight="bold"))
            x += 28 + gap
        else:
            body.append(_circle(x + 7, 10, 7, fill="white", sw=0.8))
            body.append(_text(x + 7, 10, label, 3.6, weight="bold"))
            x += 14 + gap
    return x, h, "".join(body)


def fig_tally(p: dict):
    rows = p.get("rows")
    if rows is None:
        rows = [{"label": "", "count": p.get("count", 0)}]
    if len(rows) > 12:
        raise FigureError("tally supports up to 12 rows")
    label_w = 24 if any(r.get("label") for r in rows) else 0
    body = []
    max_x = label_w
    for i, r in enumerate(rows):
        n = int(r.get("count", 0))
        if n < 0 or n > 60:
            raise FigureError("tally count must be 0..60")
        y = 1 + i * 10
        if r.get("label"):
            body.append(_text(0, y + 4, r["label"], 3.6, anchor="start"))
        x = label_w
        for g in range(n // 5):
            for k in range(4):
                body.append(_line(x + k * 2.2, y, x + k * 2.2, y + 8, 0.7))
            body.append(_line(x - 0.6, y + 7.5, x + 7.4, y + 0.5, 0.7))
            x += 12
        for k in range(n % 5):
            body.append(_line(x + k * 2.2, y, x + k * 2.2, y + 8, 0.7))
        x += (n % 5) * 2.2
        max_x = max(max_x, x)
    return max(max_x + 2, 20), len(rows) * 10 + 1, "".join(body)


def fig_pictograph(p: dict):
    rows = p.get("rows") or []
    if not rows or len(rows) > 10:
        raise FigureError("pictograph needs 1..10 rows")
    per = int(p.get("per", 1))
    kind = p.get("symbol", "circle")
    size = 6.0
    label_w = 26
    body = []
    max_n = 0
    for i, r in enumerate(rows):
        n = float(_num(r.get("count", 0), "count")) / per
        if n < 0 or n > 20:
            raise FigureError("pictograph shows at most 20 symbols per row")
        y = 1 + i * (size + 3) + size / 2
        body.append(_text(0, y, r.get("label", ""), 3.6, anchor="start"))
        full = int(n)
        for k in range(full):
            body.append(_glyph(kind, label_w + k * (size + 2) + size / 2, y, size, SHADE))
        if n - full >= 0.5:
            body.append(f'<path d="M {_f(label_w + full * (size + 2))} {_f(y - size / 2)} L {_f(label_w + full * (size + 2))} {_f(y + size / 2)} A {_f(size / 2)} {_f(size / 2)} 0 0 1 {_f(label_w + full * (size + 2))} {_f(y - size / 2)} Z" fill="{SHADE}" stroke-width="0.6"/>')
        max_n = max(max_n, math.ceil(n))
    w = label_w + max_n * (size + 2) + 2
    h = len(rows) * (size + 3) + 5
    body.append(_text(0, h - 1.5, f"Key: 1 symbol = {per}", 3.2, anchor="start"))
    return w, h, "".join(body)


def fig_ruler(p: dict):
    length = int(p.get("length_cm", 10))
    if not (1 <= length <= 30):
        raise FigureError("ruler length must be 1..30 cm")
    scale = float(p.get("cm_mm", 8))  # drawn mm per cm (compressed by default)
    w = length * scale + 8
    objs = p.get("objects") or []
    top = 4 + 8 * len(objs)
    body = [_rect(2, top, length * scale + 4, 12, fill="white", sw=0.6)]
    for i in range(length * 10 + 1):
        x = 4 + i * scale / 10
        tick = 5 if i % 10 == 0 else (3.2 if i % 5 == 0 else 1.8)
        body.append(_line(x, top, x, top + tick, 0.5 if i % 10 == 0 else 0.3))
        if i % 10 == 0:
            body.append(_text(x, top + 9, str(i // 10), 3.2))
    for j, o in enumerate(objs):
        a, b = float(_num(o.get("from_cm", 0), "from_cm")), float(_num(o.get("to_cm"), "to_cm"))
        if not (0 <= a < b <= length):
            raise FigureError("ruler objects must fit on the ruler")
        y = 4 + j * 8
        body.append(_rect(4 + a * scale, y, (b - a) * scale, 5, fill=SHADE, sw=0.6))
        if o.get("label"):
            body.append(_text(4 + (a + b) / 2 * scale, y + 2.5, o["label"], 3.0))
    return w, top + 14, "".join(body)


def fig_blank(p: dict):
    w, h = float(p.get("width_mm", 80)), float(p.get("height_mm", 40))
    style = p.get("style", "box")
    body = [_rect(0.4, 0.4, w - 0.8, h - 0.8, fill="white", sw=0.5)]
    sp = float(p.get("spacing_mm", 5 if style != "lines" else 8))
    if style == "grid":
        x = sp
        while x < w - 0.8:
            body.append(_line(x, 0.4, x, h - 0.4, 0.2))
            x += sp
        y = sp
        while y < h - 0.8:
            body.append(_line(0.4, y, w - 0.4, y, 0.2))
            y += sp
    elif style == "dots":
        y = sp
        while y < h:
            x = sp
            while x < w:
                body.append(_dot(x, y, 0.4))
                x += sp
            y += sp
    elif style == "lines":
        y = sp
        while y < h - 1:
            body.append(_line(2, y, w - 2, y, 0.25))
            y += sp
    return w, h, "".join(body)


def html_table(p: dict) -> str:
    headers = p.get("headers") or []
    rows = p.get("rows") or []
    if not rows and not headers:
        raise FigureError("table needs headers or rows")
    ncol = len(headers) if headers else len(rows[0])
    for r in rows:
        if not isinstance(r, list) or len(r) != ncol:
            raise FigureError("table rows must all have the same number of cells as the header")
    widths = p.get("col_widths_mm")
    from .markup import inline
    out = ['<table class="ws-table">']
    if p.get("caption"):
        out.append(f"<caption>{inline(p['caption'])}</caption>")
    if widths:
        out.append("<colgroup>" + "".join(f'<col style="width:{_f(w)}mm">' for w in widths) + "</colgroup>")
    if headers:
        out.append("<thead><tr>" + "".join(f"<th>{inline(h)}</th>" for h in headers) + "</tr></thead>")
    out.append("<tbody>")
    rh = p.get("row_height_mm")
    for r in rows:
        style = f' style="height:{_f(rh)}mm"' if rh else ""
        out.append(f"<tr{style}>" + "".join(f'<td class="{"fillcell" if c is None else ""}">{"" if c is None else inline(c)}</td>' for c in r) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def html_image(p: dict, base_dir: Path | None) -> str:
    src = p.get("src")
    if not src:
        raise FigureError("image needs src")
    path = Path(src)
    if not path.is_absolute() and base_dir is not None:
        path = Path(base_dir) / path
    if not path.exists():
        raise FigureError(f"image file not found: {path}")
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    w = float(p.get("width_mm", 60))
    return f'<img class="fig" alt="{_esc(p.get("alt", ""))}" style="width:{_f(w)}mm" src="data:{mime};base64,{data}">'


_RENDERERS = {
    "number_line": fig_number_line, "fraction_bar": fig_fraction_bar, "fraction_circle": fig_fraction_circle,
    "grid": fig_grid, "base_ten": fig_base_ten, "ten_frame": fig_ten_frame, "clock": fig_clock,
    "path": fig_path, "polygon": fig_polygon, "angle": fig_angle, "bar_chart": fig_bar_chart,
    "pictograph": fig_pictograph, "tally": fig_tally, "blank": fig_blank, "shapes_row": fig_shapes_row,
    "money": fig_money, "ruler": fig_ruler,
}


def _check_colour_keys(obj, path="figure") -> list[str]:
    problems = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in _COLOUR_KEYS:
                problems.append(f"{path}.{k}: colour is not accepted; figures stay answer-neutral in one ink")
            problems += _check_colour_keys(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            problems += _check_colour_keys(v, f"{path}[{i}]")
    return problems


def render_figure(fig: dict, base_dir: Path | None = None) -> str:
    if not isinstance(fig, dict):
        raise FigureError("figure must be an object")
    t = fig.get("type")
    if t == "table":
        return html_table(fig)
    if t == "image":
        return html_image(fig, base_dir)
    fn = _RENDERERS.get(t)
    if fn is None:
        raise FigureError(f"unknown figure type {t!r}; supported: {', '.join(FIGURE_TYPES)}")
    try:
        w, h, body = fn(fig)
    except FigureError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise FigureError(f"{t}: {e}") from None
    caption = fig.get("caption")
    svg = _svg(w, h, body)
    if caption:
        from .markup import inline
        return f'<figure class="figwrap">{svg}<figcaption>{inline(caption)}</figcaption></figure>'
    return svg


def validate_figure(fig: dict, base_dir: Path | None = None) -> list[str]:
    problems = _check_colour_keys(fig)
    try:
        render_figure(fig, base_dir)
    except FigureError as e:
        problems.append(str(e))
    return problems


def figure_facts(fig: dict) -> dict:
    """Facts the oracle can compare against an answer (shaded fraction, counts, equal parts)."""
    facts: dict = {}
    t = fig.get("type")
    try:
        if t in ("fraction_bar", "fraction_circle"):
            parts_list = fig.get("bars") or fig.get("circles") or [fig]
            per = []
            for b in parts_list:
                parts, edges, shaded = _bar_spec(b)
                widths = [edges[i + 1] - edges[i] for i in range(parts)]
                per.append({
                    "parts": parts,
                    "shaded_count": len(shaded),
                    "equal_parts": len(set(widths)) == 1,
                    "shaded_fraction": sum((widths[i] for i in shaded), Fraction(0)),
                })
            facts["bars"] = per
            if len(per) == 1:
                facts.update(per[0])
        elif t == "grid":
            rows, cols = int(fig.get("rows", 1)), int(fig.get("cols", 1))
            shaded = fig.get("shaded")
            n = shaded if isinstance(shaded, int) else len(shaded or [])
            facts.update({"cells": rows * cols, "shaded_count": n, "shaded_fraction": Fraction(n, rows * cols), "equal_parts": True})
        elif t == "shapes_row":
            facts["count"] = sum(int(s.get("count", 1)) for s in fig.get("shapes") or [])
        elif t == "ten_frame":
            facts["count"] = int(fig.get("filled", 0))
        elif t == "base_ten":
            facts["value"] = Fraction(100 * int(fig.get("hundreds", 0)) + 10 * int(fig.get("tens", 0)) + int(fig.get("ones", 0)))
        elif t == "tally":
            rows = fig.get("rows")
            facts["count"] = sum(int(r.get("count", 0)) for r in rows) if rows else int(fig.get("count", 0))
        elif t == "money":
            facts["value"] = sum((Fraction(_num(i.get("value"))) for i in fig.get("items") or []), Fraction(0))
        elif t == "clock":
            if fig.get("hands", True):
                facts["time"] = f"{int(fig.get('hour'))}:{int(fig.get('minute', 0)):02d}"
        elif t == "angle":
            facts["degrees"] = _num(fig.get("degrees", 60))
        elif t == "path":
            k = fig.get("kind", "segment")
            facts["is_segment"] = k == "segment"
            facts["endpoints"] = {"segment": 2, "bent": 2, "curve": 2, "ray": 1, "ray_reverse": 1, "line": 0}.get(k)
            facts["straight"] = k in ("segment", "ray", "ray_reverse", "line")
    except (FigureError, TypeError, ValueError):
        return facts
    return facts
