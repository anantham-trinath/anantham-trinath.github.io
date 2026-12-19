"""House-style SVG building blocks for teaching diagrams.

Usage from a generator script:

    import sys
    sys.path.insert(0, "<repo>/.claude/skills/fresher-lecture/scripts")
    from svg_kit import *

    W, H = 820, 420
    body = [
        title_block(W, "Prefill vs decode", "Example: “The capital of India is”"),
        box(40, 100, 300, 120, fill=PURPLE_BG, stroke=PURPLE),
        label(60, 124, "STEP 1 · PREFILL"),
        *wrap(60, 150, "Reads all 5 prompt tokens in one parallel pass.", 34, fill=PURPLE_TXT),
        arrow(340, 160, 460, 160),
    ]
    save("public/teaching/ai-agentic/images/infer-demo.svg", svg(W, H, body, "Prefill reads the prompt, decode adds one token per step"))

All functions return strings. Text is XML-escaped automatically.
"""
from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
MONO = "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"

BG, CARD, BORDER, CARD_HI = "#0f172a", "#1e293b", "#334155", "#334155"
TEXT, SOFT, MUTED, DIM = "#f1f5f9", "#cbd5e1", "#94a3b8", "#64748b"

PURPLE_BG, PURPLE, PURPLE_TXT = "#2e1065", "#8b5cf6", "#ede9fe"   # input / tokens
ORANGE_BG, ORANGE, ORANGE_TXT = "#431407", "#f97316", "#fed7aa"   # weights / parameters
GREEN_BG, GREEN, GREEN_TXT = "#064e3b", "#10b981", "#d1fae5"      # output / good path
BLUE_BG, BLUE, BLUE_TXT = "#172554", "#3b82f6", "#dbeafe"         # memory / state / cache
RED_BG, RED, RED_TXT = "#450a0a", "#ef4444", "#fee2e2"            # error / cost

MIN_FONT = 11
_MARKERS = {"arr": MUTED, "arrg": GREEN, "arro": ORANGE, "arrb": BLUE, "arrr": RED, "arrp": PURPLE}


def _esc(s: object) -> str:
    return escape(str(s), {'"': "&quot;"})


def svg(w: int, h: int, body: list[str] | str, title: str) -> str:
    """Wrap body elements in a full SVG document with background, title and arrow markers."""
    content = "\n".join(body) if isinstance(body, list) else body
    markers = "\n".join(
        f'  <marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
        for mid, col in _MARKERS.items()
    )
    tt = _esc(title)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{tt}">\n<title>{tt}</title>\n<defs>\n{markers}\n</defs>\n'
        f'<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>\n{content}\n</svg>\n'
    )


def t(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", family=FONT, extra="") -> str:
    """Single line of text. Raises if the font is below the readable minimum."""
    if size < MIN_FONT:
        raise ValueError(f"font-size {size} < {MIN_FONT}px is unreadable on mobile: {s!r}")
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{_esc(s)}</text>'
    )


def mono(x, y, s, size=13, fill=TEXT, weight=500, anchor="start") -> str:
    return t(x, y, s, size, fill, weight, anchor, MONO)


def label(x, y, s, fill=MUTED, anchor="start") -> str:
    """Small uppercase section label, e.g. 'STEP 1 · TOKENS'."""
    return t(x, y, str(s).upper(), 11, fill, 600, anchor, extra='letter-spacing="1.2"')


def wrap(x, y, s, width_chars, size=13, fill=SOFT, line_h=None, anchor="start", weight=400) -> list[str]:
    """Wrap text to width_chars per line (≈ box_width / (size*0.55)). Returns text elements."""
    lh = line_h or round(size * 1.45)
    lines = textwrap.wrap(str(s), width_chars) or [""]
    return [t(x, y + i * lh, ln, size, fill, weight, anchor) for i, ln in enumerate(lines)]


def chars_for(width_px: float, size: int = 13) -> int:
    """Approximate characters that fit in width_px at a given font size."""
    return max(4, int(width_px / (size * 0.56)))


def box(x, y, w, h, fill=CARD, stroke=BORDER, rx=12, dash="", extra="") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.5"{d} {extra}/>')


def highlight(x, y, w, h, color=GREEN, rx=14) -> str:
    """'Notice this' outline drawn around an area."""
    return (f'<rect x="{x - 5}" y="{y - 5}" width="{w + 10}" height="{h + 10}" rx="{rx}" fill="none" '
            f'stroke="{color}" stroke-width="2.5" stroke-dasharray="6 4"/>')


def arrow(x1, y1, x2, y2, marker="arr", color=None, dash="", width=2) -> str:
    col = color or _MARKERS.get(marker, MUTED)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{width}"'
            f'{d} marker-end="url(#{marker})"/>')


def path_arrow(d, marker="arr", color=None, dash="") -> str:
    """Curved/elbow arrow from an SVG path string, e.g. 'M10,10 C60,10 60,80 110,80'."""
    col = color or _MARKERS.get(marker, MUTED)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2"{da} marker-end="url(#{marker})"/>'


def maps_to(x1, y1, x2, y2, text="", color=MUTED) -> list[str]:
    """Dashed analogy connector with an optional mid label."""
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.5" stroke-dasharray="5 4"/>']
    if text:
        out.append(t((x1 + x2) / 2, (y1 + y2) / 2 - 6, text, 11, color, 600, "middle"))
    return out


def chip(x, y, s, w=None, fill=CARD_HI, stroke="#475569", txt=TEXT, size=14, h=28, family=FONT) -> list[str]:
    """Rounded token/word pill. Width auto-sized from text if not given."""
    width = w or max(36, int(len(str(s)) * size * 0.6) + 20)
    return [box(x, y, width, h, fill, stroke, 8),
            t(x + width / 2, y + h / 2 + size * 0.35, s, size, txt, 500, "middle", family)]


def cell_color(v: float) -> str:
    """Heatmap colour: orange positive, blue negative, stronger = larger |v| (clamped at 1)."""
    a = 0.18 + 0.75 * min(abs(v), 1)
    return f"rgba(249,115,22,{a:.2f})" if v >= 0 else f"rgba(59,130,246,{a:.2f})"


def grid(x, y, values, cell_w=54, cell_h=30, fmt="{:.2f}", row_labels=None, col_labels=None, heat=True) -> list[str]:
    """Matrix/tensor drawing. values = list of rows. Labels drawn left/top when given."""
    out: list[str] = []
    if col_labels:
        for j, c in enumerate(col_labels):
            out.append(t(x + j * cell_w + cell_w / 2, y - 8, c, 11, MUTED, 600, "middle"))
    for i, row in enumerate(values):
        if row_labels:
            out.append(t(x - 10, y + i * cell_h + cell_h / 2 + 4, row_labels[i], 13, SOFT, 500, "end"))
        for j, v in enumerate(row):
            fill = cell_color(v) if heat and isinstance(v, (int, float)) else CARD
            out.append(f'<rect x="{x + j * cell_w}" y="{y + i * cell_h}" width="{cell_w - 2}" '
                       f'height="{cell_h - 2}" rx="4" fill="{fill}" stroke="{BORDER}"/>')
            s = fmt.format(v) if isinstance(v, (int, float)) else str(v)
            out.append(mono(x + j * cell_w + (cell_w - 2) / 2, y + i * cell_h + cell_h / 2 + 4, s, 12, TEXT, 500, "middle"))
    return out


def title_block(w, title, subtitle="") -> str:
    parts = [t(w / 2, 42, title, 22, TEXT, 700, "middle")]
    if subtitle:
        parts.append(t(w / 2, 66, subtitle, 13, MUTED, 400, "middle"))
    return "\n".join(parts)


def step_badge(x, y, n, color=PURPLE) -> list[str]:
    """Circled step number."""
    return [f'<circle cx="{x}" cy="{y}" r="13" fill="{color}"/>', t(x, y + 5, n, 13, "#ffffff", 700, "middle")]


def save(path: str | Path, content: str) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    print(f"wrote {p} ({len(content):,} bytes)")
    return p


__all__ = [n for n in dir() if not n.startswith("_") and n not in {"annotations", "textwrap", "Path", "escape"}]
