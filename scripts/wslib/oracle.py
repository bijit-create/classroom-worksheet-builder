"""Exact arithmetic oracle for answer keys.

Evaluates a restricted arithmetic grammar with fractions.Fraction so that a
written key can be checked mechanically. No eval(); an AST whitelist only.
Anything outside the grammar raises OracleError and the caller records
ORACLE_SKIPPED or CHECK_INVALID instead of guessing.
"""
from __future__ import annotations

import ast
import math
import re
from fractions import Fraction
from typing import Iterable

__all__ = [
    "OracleError", "evaluate", "parse_quantity", "parse_value", "values_equal",
    "format_value", "normalise_compare", "sort_values",
]


class OracleError(ValueError):
    """Raised when an expression or value cannot be handled exactly."""


_UNICODE_FRACTIONS = {
    "½": "1/2", "⅓": "1/3", "⅔": "2/3", "¼": "1/4", "¾": "3/4", "⅕": "1/5",
    "⅖": "2/5", "⅗": "3/5", "⅘": "4/5", "⅙": "1/6", "⅚": "5/6", "⅛": "1/8",
    "⅜": "3/8", "⅝": "5/8", "⅞": "7/8",
}
_CURRENCY = re.compile(r"(₹|Rs\.?|INR|\$|€|£)", re.I)
_MIXED = re.compile(r"(?<![\w/.])(-?)(\d+)\s+(\d+)\s*/\s*(\d+)(?![\w/.])")
_QUANTITY = re.compile(
    r"^\s*(?P<num>[-+]?(?:\d+\s+\d+\s*/\s*\d+|\d+\s*/\s*\d+|\d*\.\d+|\d+))"
    r"\s*(?P<unit>[A-Za-z°²³%][A-Za-z°²³%\s]*)?\s*$"
)
_THOUSANDS = re.compile(r"(?<=\d),(?=\d{2,3}(?!\d))")
_MAX_POW = 12


def _normalise_expr(expr: str) -> str:
    s = expr.strip()
    for k, v in _UNICODE_FRACTIONS.items():
        s = s.replace(k, "(" + v + ")")
    if re.fullmatch(r"[\d\s()+\-*/x×÷^.,]+", s):
        s = s.replace("x", "*")
    s = s.replace("×", "*").replace("÷", "/").replace("−", "-").replace("–", "-").replace("^", "**")
    s = _THOUSANDS.sub("", s)

    def _mix(m: re.Match) -> str:
        sign, whole, n, d = m.groups()
        core = f"({whole}+{n}/{d})"
        return f"(-{core})" if sign == "-" else core

    return _MIXED.sub(_mix, s)


def _to_fraction(v) -> Fraction:
    if isinstance(v, Fraction):
        return v
    if isinstance(v, bool):
        raise OracleError("booleans are not numbers")
    if isinstance(v, int):
        return Fraction(v)
    if isinstance(v, float):
        return Fraction(str(v))
    if isinstance(v, str):
        f = parse_value(v)
        if f is None:
            raise OracleError(f"cannot read number from {v!r}")
        return f
    raise OracleError(f"unsupported value {v!r}")


def _sqrt(x: Fraction) -> Fraction:
    if x < 0:
        raise OracleError("square root of a negative number")
    n, d = math.isqrt(x.numerator), math.isqrt(x.denominator)
    if n * n != x.numerator or d * d != x.denominator:
        raise OracleError(f"sqrt({x}) is not exact; use a decimal tolerance instead")
    return Fraction(n, d)


def _round(x: Fraction, places=0) -> Fraction:
    p = int(_to_fraction(places))
    q = Fraction(10) ** p
    return Fraction(round(x * q)) / q


_FUNCS = {
    "abs": lambda a: abs(a),
    "min": lambda *a: min(a),
    "max": lambda *a: max(a),
    "frac": lambda a, b: a / b,
    "sqrt": _sqrt,
    "round": _round,
    "floor": lambda a: Fraction(math.floor(a)),
    "ceil": lambda a: Fraction(math.ceil(a)),
    "gcd": lambda a, b: Fraction(math.gcd(int(a), int(b))),
    "lcm": lambda a, b: Fraction(abs(int(a) * int(b)) // math.gcd(int(a), int(b))),
    "pct": lambda a: a / 100,
}


def evaluate(expr: str, variables: dict | None = None) -> Fraction:
    """Evaluate an arithmetic expression exactly. Variables are numbers or numeric strings."""
    if not isinstance(expr, str) or not expr.strip():
        raise OracleError("empty expression")
    src = _normalise_expr(expr)
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError as e:
        raise OracleError(f"cannot parse {expr!r}: {e.msg}") from None
    env = {k: _to_fraction(v) for k, v in (variables or {}).items()}

    def ev(node) -> Fraction:
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant):
            return _to_fraction(node.value)
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            raise OracleError(f"unknown name {node.id!r}")
        if isinstance(node, ast.UnaryOp):
            v = ev(node.operand)
            if isinstance(node.op, ast.USub):
                return -v
            if isinstance(node.op, ast.UAdd):
                return v
            raise OracleError("unsupported unary operator")
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            op = node.op
            if isinstance(op, ast.Add):
                return a + b
            if isinstance(op, ast.Sub):
                return a - b
            if isinstance(op, ast.Mult):
                return a * b
            if isinstance(op, ast.Div):
                if b == 0:
                    raise OracleError("division by zero")
                return a / b
            if isinstance(op, ast.FloorDiv):
                if b == 0:
                    raise OracleError("division by zero")
                return Fraction(a // b)
            if isinstance(op, ast.Mod):
                if b == 0:
                    raise OracleError("division by zero")
                return a % b
            if isinstance(op, ast.Pow):
                if b.denominator != 1 or abs(b) > _MAX_POW:
                    raise OracleError("exponent must be a small integer")
                return a ** int(b)
            raise OracleError("unsupported operator")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCS or node.keywords:
                raise OracleError("unsupported function call")
            args = [ev(a) for a in node.args]
            try:
                return _to_fraction(_FUNCS[node.func.id](*args))
            except (TypeError, ValueError, ZeroDivisionError) as e:
                raise OracleError(str(e)) from None
        raise OracleError(f"unsupported syntax: {type(node).__name__}")

    return ev(tree)


def parse_quantity(text) -> tuple[Fraction | None, str | None]:
    """Read '1 1/2', '0.75', '₹ 45', '12 cm', '3/4' -> (Fraction, unit). Non-numeric -> (None, None)."""
    if isinstance(text, bool):
        return None, None
    if isinstance(text, (int, float, Fraction)):
        return _to_fraction(text), None
    if not isinstance(text, str):
        return None, None
    s = text.strip()
    for k, v in _UNICODE_FRACTIONS.items():
        s = s.replace(k, " " + v)
    s = _THOUSANDS.sub("", _CURRENCY.sub("", s)).replace("−", "-").replace("–", "-").strip()
    m = _QUANTITY.match(s)
    if not m:
        return None, None
    num = m.group("num")
    unit = (m.group("unit") or "").strip() or None
    try:
        if "/" in num:
            compact = re.sub(r"\s*/\s*", "/", num)
            parts = compact.split()
            if len(parts) == 2:  # mixed number
                whole = Fraction(parts[0])
                n, d = parts[1].split("/")
                frac = Fraction(int(n), int(d))
                val = whole - frac if parts[0].startswith("-") else whole + frac
            else:
                n, d = compact.split("/")
                val = Fraction(int(n), int(d))
        else:
            val = Fraction(num.replace(" ", ""))
    except (ValueError, ZeroDivisionError):
        return None, None
    return val, unit


def parse_value(text) -> Fraction | None:
    return parse_quantity(text)[0]


def values_equal(a, b, tolerance=None, unit: str | None = None) -> bool:
    """Numeric equality of two written values. Units, when both present, must agree."""
    va, ua = parse_quantity(a)
    vb, ub = parse_quantity(b)
    if va is None or vb is None:
        return False
    if ua and ub and ua.replace(" ", "").lower() != ub.replace(" ", "").lower():
        return False
    if unit and ua and ua.replace(" ", "").lower() != unit.replace(" ", "").lower():
        return False
    if tolerance is not None:
        return abs(va - vb) <= _to_fraction(tolerance)
    return va == vb


def format_value(v: Fraction, fmt: str = "auto") -> str:
    """Render a Fraction: auto -> integer or n/d; decimal; mixed; fraction; integer."""
    v = _to_fraction(v)
    if fmt == "integer":
        if v.denominator != 1:
            raise OracleError(f"{v} is not an integer")
        return str(v.numerator)
    if fmt == "decimal":
        d = v.denominator
        while d % 2 == 0:
            d //= 2
        while d % 5 == 0:
            d //= 5
        if d != 1:
            raise OracleError(f"{v} is not a terminating decimal")
        s = f"{float(v):.12f}".rstrip("0").rstrip(".")
        return s if s not in ("", "-0") else "0"
    if fmt == "mixed" and v.denominator != 1 and abs(v) > 1:
        sign = "-" if v < 0 else ""
        w, r = divmod(abs(v.numerator), v.denominator)
        return f"{sign}{w} {r}/{v.denominator}"
    if v.denominator == 1:
        return str(v.numerator)
    return f"{v.numerator}/{v.denominator}"


_COMPARE_WORDS = {
    "<": "<", ">": ">", "=": "=", "==": "=", "less": "<", "less than": "<", "smaller": "<",
    "smaller than": "<", "lesser": "<", "greater": ">", "greater than": ">", "bigger": ">",
    "bigger than": ">", "more": ">", "more than": ">", "larger": ">", "larger than": ">",
    "equal": "=", "equal to": "=", "same": "=", "the same": "=",
}


def normalise_compare(text) -> str | None:
    if not isinstance(text, str):
        return None
    t = text.strip().lower().rstrip(".")
    t = t.replace("is ", "").strip()
    return _COMPARE_WORDS.get(t)


def sort_values(values: Iterable, direction: str = "asc") -> list:
    """Sort written values numerically; returns the original strings in order."""
    keyed = []
    for v in values:
        f = parse_value(v) if not isinstance(v, Fraction) else v
        if f is None:
            raise OracleError(f"cannot order non-numeric value {v!r}")
        keyed.append((f, v))
    keyed.sort(key=lambda p: p[0], reverse=(direction == "desc"))
    return [v for _, v in keyed]
