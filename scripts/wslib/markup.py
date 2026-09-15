"""Learner-facing inline markup and text utilities.

Authors write plain text with a tiny markup set so worksheets stay readable in
JSON and render cleanly:

  **bold**        __underline__      _{sub}    ^{sup}
  [[3/4]]         stacked fraction   [[1 3/4]] mixed number
  ____            a fill-in blank (4+ underscores; longer runs = wider blank)
  \\n              line break

Everything is HTML-escaped first, so authored text can never inject markup.
"""
from __future__ import annotations

import html
import re

__all__ = ["inline", "plain", "sentences", "words", "contains_word"]

_FRAC = re.compile(r"\[\[\s*(?:(-?\d+)\s+)?(-?\d+)\s*/\s*(\d+)\s*\]\]")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_UND = re.compile(r"__(.+?)__")
_SUB = re.compile(r"_\{(.+?)\}")
_SUP = re.compile(r"\^\{(.+?)\}")
_BLANK = re.compile(r"_{4,}")
_SENT_SPLIT = re.compile(r"(?<=[.!?।])\s+")
_WORD = re.compile(r"[\wऀ-ॿ][\wऀ-ॿ'’\-/]*", re.U)


def _frac_html(m: re.Match) -> str:
    whole, n, d = m.group(1), m.group(2), m.group(3)
    core = f'<span class="frac"><span class="num">{n}</span><span class="den">{d}</span></span>'
    if whole:
        return f'<span class="mixed">{whole}{core}</span>'
    return core


_SENTINEL = "\x00"


def _pull_blanks(s: str) -> tuple[str, list[int]]:
    """Replace every ____ run with an underscore-free sentinel.

    Blanks must come out before the emphasis patterns run: `__underline__` would
    otherwise pair the tail of one blank with the head of the next and underline the
    words between them ("A square has ____ equal sides and ____ right angles").
    """
    widths: list[int] = []

    def take(m: re.Match) -> str:
        widths.append(min(70, 8 + 4 * len(m.group(0))))
        return f"{_SENTINEL}{len(widths) - 1}{_SENTINEL}"

    return _BLANK.sub(take, s), widths


def _put_blanks(s: str, widths: list[int], render) -> str:
    for i, w in enumerate(widths):
        s = s.replace(f"{_SENTINEL}{i}{_SENTINEL}", render(w))
    return s


def inline(text) -> str:
    """Escape and convert inline markup to HTML."""
    if text is None:
        return ""
    s = html.escape(str(text), quote=False).replace(_SENTINEL, "")
    s, widths = _pull_blanks(s)
    s = _FRAC.sub(_frac_html, s)
    s = _BOLD.sub(r"<b>\1</b>", s)
    s = _UND.sub(r"<u>\1</u>", s)
    s = _SUB.sub(r"<sub>\1</sub>", s)
    s = _SUP.sub(r"<sup>\1</sup>", s)
    s = _put_blanks(s, widths, lambda w: f'<span class="blank" style="min-width:{w}mm"></span>')
    return s.replace("\n", "<br>")


def plain(text) -> str:
    """Strip markup for word counts and leak scans."""
    if text is None:
        return ""
    s = str(text).replace(_SENTINEL, "")
    s, widths = _pull_blanks(s)
    s = _FRAC.sub(lambda m: (m.group(1) + " " if m.group(1) else "") + m.group(2) + "/" + m.group(3), s)
    s = _BOLD.sub(r"\1", s)
    s = _UND.sub(r"\1", s)
    s = _SUB.sub(r"\1", s)
    s = _SUP.sub(r"\1", s)
    s = _put_blanks(s, widths, lambda w: " ___ ")
    return re.sub(r"\s+", " ", s).strip()


def sentences(text) -> list[str]:
    s = plain(text)
    if not s:
        return []
    return [p.strip() for p in _SENT_SPLIT.split(s) if p.strip()]


def words(text) -> list[str]:
    return _WORD.findall(plain(text))


def contains_word(haystack: str, needle: str) -> bool:
    """Whole-word, case-insensitive containment of a short phrase."""
    h = plain(haystack).lower()
    n = plain(needle).lower().strip()
    if not n:
        return False
    return re.search(r"(?<![\w/])" + re.escape(n) + r"(?![\w/])", h) is not None
