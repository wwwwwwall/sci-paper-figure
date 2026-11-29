#!/usr/bin/env python3
"""
Algorithmic Layout, TrueType Font-Metric Auto-Max-Fit & Rich Micro-Diagram Extension
for `svg_fig1_composer.py`.

Implements the "Outer Boundary Box -> Inner Auto-Max-Fit Content Box" design doctrine:
  1. Exact millimeter glyph measurement using real system TrueType fonts (Helvetica / Times)
     via PIL.ImageFont.truetype — never rough character-count guesses.
  2. Descending font-size + smart multi-line (`\\n`) word-wrap solver: searches from `max_pt`
     downward to pick the LARGEST legible font size that fills the inner content box cleanly
     with zero overflow and zero hollow dead whitespace.
  3. Tight recursive box partitioning (`Box.inset`, `hstack`, `vstack`, `grid`) for dense
     "text + graphic interleaving" (字图穿插).
  4. High-craft domain micro-diagrams: Transformer & ResNet mini blocks, FeFET / 1T1R RRAM /
     nvCap device symbols, crossbar with I/O drivers, CSV file glyphs, multi-channel parallel
     waves, dynamic-memristor delay rings, and true arbitrary-angle rotated optical benches!
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Sequence

from PIL import ImageFont

from svg_fig1_composer import PT_TO_MM, TONES, SciFigCanvas, _esc, format_rich_text

def _mpl_ttf(filename: str) -> str:
    try:
        import matplotlib
        return str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / filename)
    except Exception:
        return ""


# Cross-platform system font paths (macOS / Linux / Windows + Matplotlib bundled DejaVu fallback)
_FONT_FILES = {
    ("sans", False): [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        _mpl_ttf("DejaVuSans.ttf"),
    ],
    ("sans", True): [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        _mpl_ttf("DejaVuSans-Bold.ttf"),
    ],
    ("serif", False): [
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/System/Library/Fonts/Times.ttc",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "C:/Windows/Fonts/times.ttf",
        _mpl_ttf("DejaVuSerif.ttf"),
    ],
    ("serif", True): [
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "/System/Library/Fonts/Times.ttc",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "C:/Windows/Fonts/timesbd.ttf",
        _mpl_ttf("DejaVuSerif-Bold.ttf"),
    ],
}


@lru_cache(maxsize=256)
def _load_pil_font(family: str, bold: bool, px_size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    key = ("serif" if "times" in family.lower() or "serif" in family.lower() else "sans", bool(bold))
    for path in _FONT_FILES[key]:
        if not path:
            continue
        if Path(path).is_file():
            try:
                # Helvetica.ttc index 0=Regular, 1=Bold
                idx = 1 if (path.endswith("Helvetica.ttc") and bold) else 0
                return ImageFont.truetype(path, size=max(8, px_size), index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(path, size=max(8, px_size))
                except Exception:
                    continue
    return ImageFont.load_default()


def _strip_rich_markup(s: str) -> str:
    return re.sub(r"[_^]\{([^}]+)\}", r"\1", s)


def measure_line_mm(text: str, size_pt: float, family: str = "sans", bold: bool = False) -> tuple[float, float]:
    """Measure exact (width_mm, height_mm) of a single line using real TrueType metrics at 400 DPI."""
    clean = _strip_rich_markup(text)
    if not clean:
        return 0.0, size_pt * PT_TO_MM
    dpi = 400.0
    px_size = max(10, int(round(size_pt * dpi / 72.0)))
    font = _load_pil_font(family, bold, px_size)
    # getlength gives accurate horizontal advance; bbox gives visual height
    adv_px = float(font.getlength(clean))
    # Slight safety factor (1.04) for SVG sub/superscript kerning differences in Chrome
    w_mm = (adv_px / dpi) * 25.4 * 1.04
    h_mm = size_pt * PT_TO_MM * 1.02
    return w_mm, h_mm


def balanced_wrap_lines(text: str, max_lines: int) -> list[str]:
    """Split text into up to `max_lines` visually balanced lines (preserving explicit `\\n`)."""
    if "\n" in text:
        return [ln.strip() for ln in text.split("\n") if ln.strip()]
    words = text.split()
    if max_lines <= 1 or len(words) <= 1:
        return [text]
    if max_lines >= len(words):
        return words

    # Dynamic programming minimizing sum of squared deviations from ideal line length
    n = len(words)
    total_chars = sum(len(w) for w in words) + (n - 1)
    target = total_chars / max_lines
    dp = [[(float("inf"), -1)] * (n + 1) for _ in range(max_lines + 1)]
    dp[0][0] = (0.0, -1)
    for k in range(1, max_lines + 1):
        for j in range(k, n + 1):
            for i in range(k - 1, j):
                line_len = sum(len(words[t]) for t in range(i, j)) + (j - i - 1)
                cost = dp[k - 1][i][0] + (line_len - target) ** 2
                if cost < dp[k][j][0]:
                    dp[k][j] = (cost, i)
    lines: list[str] = []
    cur = n
    for k in range(max_lines, 0, -1):
        prev = dp[k][cur][1]
        lines.append(" ".join(words[prev:cur]))
        cur = prev
    lines.reverse()
    return lines


def solve_max_fit_text(
    text: str,
    box_w: float,
    box_h: float,
    max_pt: float = 10.5,
    min_pt: float = 4.6,
    step_pt: float = 0.25,
    max_lines: int = 3,
    line_spacing: float = 1.18,
    family: str = "sans",
    bold: bool = False,
) -> tuple[float, list[str]]:
    """
    User-specified descending Auto-Max-Fit algorithm:
    Tries font sizes from `max_pt` down to `min_pt`; at each size tries 1..`max_lines`
    balanced `\\n` wraps and returns the FIRST (LARGEST!) (font_pt, lines) that fits cleanly
    inside `(box_w, box_h)`.
    """
    has_explicit_nl = "\n" in text
    line_candidates: list[list[str]] = []
    if has_explicit_nl:
        line_candidates.append([ln.strip() for ln in text.split("\n") if ln.strip()])
    else:
        max_k = min(max_lines, max(1, len(text.split())))
        for k in range(1, max_k + 1):
            line_candidates.append(balanced_wrap_lines(text, k))

    pt = max_pt
    while pt >= min_pt - 1e-6:
        for lines in line_candidates:
            widths = [measure_line_mm(ln, pt, family=family, bold=bold)[0] for ln in lines]
            max_w = max(widths) if widths else 0.0
            line_h = pt * PT_TO_MM
            total_h = line_h + max(0, len(lines) - 1) * (line_h * line_spacing)
            if max_w <= box_w and total_h <= box_h:
                return round(pt, 2), lines
        pt -= step_pt

    # Fallback at min_pt with the most wrapped candidate
    return round(min_pt, 2), line_candidates[-1]


@dataclass(frozen=True)
class Box:
    """Two-layer outer/inner layout bounding box in millimeters."""

    x: float
    y: float
    w: float
    h: float

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    @property
    def cx(self) -> float:
        return self.x + self.w * 0.5

    @property
    def cy(self) -> float:
        return self.y + self.h * 0.5

    def inset(self, pad_x: float, pad_y: float | None = None) -> "Box":
        py = pad_x if pad_y is None else pad_y
        return Box(self.x + pad_x, self.y + py, max(0.5, self.w - 2 * pad_x), max(0.5, self.h - 2 * py))

    def pad(self, left: float = 0.0, top: float = 0.0, right: float = 0.0, bottom: float = 0.0) -> "Box":
        return Box(self.x + left, self.y + top, max(0.5, self.w - left - right), max(0.5, self.h - top - bottom))

    def hstack(self, weights: Sequence[float], gap: float = 1.5) -> list["Box"]:
        total_gap = gap * max(0, len(weights) - 1)
        avail = max(1.0, self.w - total_gap)
        s = sum(weights)
        out: list[Box] = []
        cx = self.x
        for wt in weights:
            bw = avail * (wt / s)
            out.append(Box(cx, self.y, bw, self.h))
            cx += bw + gap
        return out

    def vstack(self, weights: Sequence[float], gap: float = 1.5) -> list["Box"]:
        total_gap = gap * max(0, len(weights) - 1)
        avail = max(1.0, self.h - total_gap)
        s = sum(weights)
        out: list[Box] = []
        cy = self.y
        for wt in weights:
            bh = avail * (wt / s)
            out.append(Box(self.x, cy, self.w, bh))
            cy += bh + gap
        return out


# ==================== Two-Layer Box + Auto-Max-Fit Rendering Helpers ====================

def draw_fitted_text(
    c: SciFigCanvas,
    box: Box,
    text: str,
    max_pt: float = 10.5,
    min_pt: float = 4.8,
    max_lines: int = 3,
    line_spacing: float = 1.18,
    weight: str = "600",
    color: str = "#0F172A",
    align: str = "center",
    valign: str = "middle",
    italic: bool = False,
) -> float:
    """
    Place text inside an inner content `Box` at the LARGEST font size that fits cleanly
    via real TrueType metrics + balanced `\\n` wrapping. Returns chosen font size (pt).
    """
    bold = weight in ("600", "700", "bold")
    pt, lines = solve_max_fit_text(
        text, box.w, box.h,
        max_pt=max_pt, min_pt=min_pt, max_lines=max_lines,
        line_spacing=line_spacing, family=c.font, bold=bold,
    )
    line_h = pt * PT_TO_MM
    step_y = line_h * line_spacing
    block_h = line_h + max(0, len(lines) - 1) * step_y

    if valign == "top":
        y_top = box.y + line_h * 0.84
    elif valign == "bottom":
        y_top = box.y2 - block_h + line_h * 0.84
    else:
        y_top = box.cy - block_h * 0.5 + line_h * 0.82

    if align == "left":
        tx, anchor = box.x, "start"
    elif align == "right":
        tx, anchor = box.x2, "end"
    else:
        tx, anchor = box.cx, "middle"

    for i, ln in enumerate(lines):
        c.text(tx, y_top + i * step_y, ln, size_pt=pt, weight=weight, color=color, anchor=anchor, italic=italic)
    return pt


def draw_autofit_box(
    c: SciFigCanvas,
    outer: Box,
    text: str,
    tone: str = "white",
    rx: float = 0.9,
    pad_x: float = 1.4,
    pad_y: float = 1.0,
    max_pt: float = 9.5,
    min_pt: float = 5.0,
    max_lines: int = 3,
    weight: str = "600",
    stroke_mm: float = 0.30,
    dashed: bool = False,
    border: bool = True,
    fill_override: str = "",
    stroke_override: str = "",
    text_color_override: str = "",
    align: str = "center",
) -> float:
    """
    Exact two-layer pattern:
      1) Draw outer boundary box `outer` (or keep transparent if border=False).
      2) Compute tight inner content box `outer.inset(pad_x, pad_y)`.
      3) Auto-fit text from `max_pt` downward with smart `\\n` wrapping to fill the inner box.
    """
    t = TONES.get(tone, TONES["white"])
    fill = fill_override or t["fill"]
    stroke = stroke_override or t["stroke"]
    tcol = text_color_override or t["title"]
    if border:
        da = ' stroke-dasharray="1.4,1.0"' if dashed else ""
        c.raw(
            f'<rect x="{outer.x:.2f}" y="{outer.y:.2f}" width="{outer.w:.2f}" height="{outer.h:.2f}" '
            f'rx="{rx:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_mm:.2f}"{da}/>'
        )
    inner = outer.inset(pad_x, pad_y)
    return draw_fitted_text(
        c, inner, text, max_pt=max_pt, min_pt=min_pt, max_lines=max_lines,
        weight=weight, color=tcol, align=align,
    )


def draw_titled_content_box(
    c: SciFigCanvas,
    outer: Box,
    header: str,
    tone: str = "blue",
    header_frac: float = 0.24,
    rx: float = 0.9,
    stroke_mm: float = 0.30,
    max_hdr_pt: float = 7.8,
) -> Box:
    """
    Draws an outer boundary box with a compact top header band (auto-fitted title!)
    and returns the tight inner content `Box` underneath for dense interleaved text/graphics!
    """
    t = TONES.get(tone, TONES["blue"])
    bh = max(3.8, min(6.2, outer.h * header_frac))
    c.raw(
        f'<rect x="{outer.x:.2f}" y="{outer.y:.2f}" width="{outer.w:.2f}" height="{outer.h:.2f}" '
        f'rx="{rx:.2f}" fill="#FFFFFF" stroke="{t["stroke"]}" stroke-width="{stroke_mm:.2f}"/>'
        f'<path d="M {outer.x+rx:.2f} {outer.y:.2f} H {outer.x2-rx:.2f} Q {outer.x2:.2f} {outer.y:.2f} {outer.x2:.2f} {outer.y+rx:.2f} '
        f'V {outer.y+bh:.2f} H {outer.x:.2f} V {outer.y+rx:.2f} Q {outer.x:.2f} {outer.y:.2f} {outer.x+rx:.2f} {outer.y:.2f} Z" '
        f'fill="{t["band"]}" stroke="none"/>'
        f'<line x1="{outer.x:.2f}" y1="{outer.y+bh:.2f}" x2="{outer.x2:.2f}" y2="{outer.y+bh:.2f}" '
        f'stroke="{t["stroke"]}" stroke-width="0.22" stroke-opacity="0.7"/>'
    )
    hdr_box = Box(outer.x + 1.0, outer.y + 0.4, outer.w - 2.0, bh - 0.8)
    draw_fitted_text(c, hdr_box, header, max_pt=max_hdr_pt, min_pt=5.0, max_lines=1, weight="700", color=t["title"])
    return Box(outer.x + 1.1, outer.y + bh + 0.9, outer.w - 2.2, outer.h - bh - 1.8)


# ==================== Rich Domain Micro-Diagrams ("字图穿插") ====================

def draw_transformer_micro(c: SciFigCanvas, box: Box) -> None:
    """Dense mini Transformer architecture diagram (MHA -> Lin x3 -> Self-Attn -> Residual + -> MLP/GELU)."""
    title_b, body_b = box.vstack([0.14, 0.86], gap=0.8)
    draw_fitted_text(c, title_b, "Transformer", max_pt=7.2, min_pt=5.2, weight="700", color="#1E293B")

    mha_b, plus1_b, mlp_b, plus2_b = body_b.vstack([0.48, 0.10, 0.32, 0.10], gap=0.7)
    # MHA container
    c.raw(
        f'<rect x="{mha_b.x:.2f}" y="{mha_b.y:.2f}" width="{mha_b.w:.2f}" height="{mha_b.h:.2f}" rx="0.8" '
        f'fill="#EFF5FA" stroke="#2B5B84" stroke-width="0.26"/>'
    )
    m_hdr, m_lin, m_sa, m_out = mha_b.inset(0.8, 0.6).vstack([0.22, 0.26, 0.28, 0.24], gap=0.5)
    draw_fitted_text(c, m_hdr, "Multi-Head Attn", max_pt=5.8, min_pt=4.4, weight="700", color="#1B3B5A")
    q_b, k_b, v_b = m_lin.hstack([1, 1, 1], gap=0.6)
    for lb, txt in [(q_b, "Q"), (k_b, "K"), (v_b, "V")]:
        draw_autofit_box(c, lb, txt, tone="amber", rx=0.4, pad_x=0.3, pad_y=0.2, max_pt=5.4, stroke_mm=0.20)
    draw_autofit_box(c, m_sa, "Self-Attention", tone="white", rx=0.4, pad_x=0.5, pad_y=0.2, max_pt=5.4, stroke_mm=0.22)
    draw_autofit_box(c, m_out, "Linear Proj.", tone="amber", rx=0.4, pad_x=0.5, pad_y=0.2, max_pt=5.2, stroke_mm=0.20)

    # Residual +1
    r_plus = min(1.5, plus1_b.h * 0.48)
    c.raw(
        f'<circle cx="{plus1_b.cx:.2f}" cy="{plus1_b.cy:.2f}" r="{r_plus:.2f}" fill="#FFFFFF" stroke="#334155" stroke-width="0.24"/>'
        f'<line x1="{plus1_b.cx-r_plus*0.55:.2f}" y1="{plus1_b.cy:.2f}" x2="{plus1_b.cx+r_plus*0.55:.2f}" y2="{plus1_b.cy:.2f}" stroke="#334155" stroke-width="0.22"/>'
        f'<line x1="{plus1_b.cx:.2f}" y1="{plus1_b.cy-r_plus*0.55:.2f}" x2="{plus1_b.cx:.2f}" y2="{plus1_b.cy+r_plus*0.55:.2f}" stroke="#334155" stroke-width="0.22"/>'
    )
    # Skip arc around MHA
    c.wire([(mha_b.cx, mha_b.y - 0.6), (mha_b.x - 1.1, mha_b.y - 0.6), (mha_b.x - 1.1, plus1_b.cy), (plus1_b.cx - r_plus - 0.2, plus1_b.cy)],
           color="#64748B", width_mm=0.22, arrow_end=True, corner_r=0.5)
    c.wire([(mha_b.cx, mha_b.y2), (plus1_b.cx, plus1_b.cy - r_plus - 0.1)], color="#334155", width_mm=0.24, arrow_end=False)

    # MLP container
    c.raw(
        f'<rect x="{mlp_b.x:.2f}" y="{mlp_b.y:.2f}" width="{mlp_b.w:.2f}" height="{mlp_b.h:.2f}" rx="0.8" '
        f'fill="#F8FAFC" stroke="#475569" stroke-width="0.24"/>'
    )
    f1, g_b, f2 = mlp_b.inset(0.8, 0.5).vstack([0.36, 0.28, 0.36], gap=0.4)
    draw_autofit_box(c, f1, "Linear (FFN)", tone="amber", rx=0.4, pad_x=0.4, pad_y=0.15, max_pt=5.2, stroke_mm=0.20)
    draw_fitted_text(c, g_b, "GELU", max_pt=5.0, min_pt=4.2, weight="600", color="#475569")
    draw_autofit_box(c, f2, "Linear (FFN)", tone="amber", rx=0.4, pad_x=0.4, pad_y=0.15, max_pt=5.2, stroke_mm=0.20)
    c.wire([(plus1_b.cx, plus1_b.cy + r_plus), (mlp_b.cx, mlp_b.y)], color="#334155", width_mm=0.24, arrow_end=False)

    # Residual +2
    c.raw(
        f'<circle cx="{plus2_b.cx:.2f}" cy="{plus2_b.cy:.2f}" r="{r_plus:.2f}" fill="#FFFFFF" stroke="#334155" stroke-width="0.24"/>'
        f'<line x1="{plus2_b.cx-r_plus*0.55:.2f}" y1="{plus2_b.cy:.2f}" x2="{plus2_b.cx+r_plus*0.55:.2f}" y2="{plus2_b.cy:.2f}" stroke="#334155" stroke-width="0.22"/>'
        f'<line x1="{plus2_b.cx:.2f}" y1="{plus2_b.cy-r_plus*0.55:.2f}" x2="{plus2_b.cx:.2f}" y2="{plus2_b.cy+r_plus*0.55:.2f}" stroke="#334155" stroke-width="0.22"/>'
    )
    c.wire([(mlp_b.cx, mlp_b.y2), (plus2_b.cx, plus2_b.cy - r_plus - 0.1)], color="#334155", width_mm=0.24, arrow_end=False)
    c.wire([(plus1_b.cx + r_plus, plus1_b.cy), (mlp_b.x2 + 1.0, plus1_b.cy), (mlp_b.x2 + 1.0, plus2_b.cy), (plus2_b.cx + r_plus + 0.2, plus2_b.cy)],
           color="#64748B", width_mm=0.22, arrow_end=True, corner_r=0.5)


def draw_resnet_micro(c: SciFigCanvas, box: Box) -> None:
    """Dense mini ResNet residual block diagram (Conv -> ReLU -> Conv -> + -> Pool)."""
    title_b, body_b = box.vstack([0.14, 0.86], gap=0.8)
    draw_fitted_text(c, title_b, "CNN / ResNet", max_pt=7.2, min_pt=5.2, weight="700", color="#1E293B")

    c1, r1, c2, plus_b, pool_b = body_b.inset(0.8, 0.4).vstack([0.23, 0.12, 0.23, 0.15, 0.27], gap=0.7)
    draw_autofit_box(c, c1, "Conv 3×3", tone="amber", rx=0.5, pad_x=0.5, pad_y=0.25, max_pt=6.0, stroke_mm=0.22)
    draw_fitted_text(c, r1, "BN · ReLU", max_pt=5.2, min_pt=4.2, weight="600", color="#475569")
    draw_autofit_box(c, c2, "Conv 3×3", tone="amber", rx=0.5, pad_x=0.5, pad_y=0.25, max_pt=6.0, stroke_mm=0.22)

    rp = min(1.6, plus_b.h * 0.46)
    c.raw(
        f'<circle cx="{plus_b.cx:.2f}" cy="{plus_b.cy:.2f}" r="{rp:.2f}" fill="#FFFFFF" stroke="#334155" stroke-width="0.24"/>'
        f'<line x1="{plus_b.cx-rp*0.55:.2f}" y1="{plus_b.cy:.2f}" x2="{plus_b.cx+rp*0.55:.2f}" y2="{plus_b.cy:.2f}" stroke="#334155" stroke-width="0.22"/>'
        f'<line x1="{plus_b.cx:.2f}" y1="{plus_b.cy-rp*0.55:.2f}" x2="{plus_b.cx:.2f}" y2="{plus_b.cy+rp*0.55:.2f}" stroke="#334155" stroke-width="0.22"/>'
    )
    draw_autofit_box(c, pool_b, "Pool / FC", tone="teal", rx=0.5, pad_x=0.5, pad_y=0.25, max_pt=5.8, stroke_mm=0.22)

    c.wire([(c1.cx, c1.y2), (c1.cx, r1.y - 0.1)], color="#334155", width_mm=0.22, arrow_end=False)
    c.wire([(c2.cx, r1.y2 + 0.1), (c2.cx, c2.y)], color="#334155", width_mm=0.22, arrow_end=False)
    c.wire([(c2.cx, c2.y2), (plus_b.cx, plus_b.cy - rp - 0.1)], color="#334155", width_mm=0.22, arrow_end=False)
    c.wire([(plus_b.cx, plus_b.cy + rp), (pool_b.cx, pool_b.y)], color="#334155", width_mm=0.22, arrow_end=True)
    # Skip connection arrow
    c.wire([(c1.cx, c1.y - 0.7), (c1.x2 + 1.0, c1.y - 0.7), (c1.x2 + 1.0, plus_b.cy), (plus_b.cx + rp + 0.2, plus_b.cy)],
           color="#2B5B84", width_mm=0.24, arrow_end=True, corner_r=0.6)


def draw_csv_file_glyph(c: SciFigCanvas, box: Box, filename: str, tone: str = "amber") -> None:
    """Crisp folded-corner document icon representing CSV trace handoff (input.csv / weight.csv)."""
    t = TONES.get(tone, TONES["amber"])
    fold = min(2.0, box.w * 0.22, box.h * 0.28)
    pts = (
        f"{box.x:.2f},{box.y:.2f} {box.x2-fold:.2f},{box.y:.2f} {box.x2:.2f},{box.y+fold:.2f} "
        f"{box.x2:.2f},{box.y2:.2f} {box.x:.2f},{box.y2:.2f}"
    )
    c.raw(
        f'<polygon points="{pts}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.26" stroke-linejoin="round"/>'
        f'<path d="M {box.x2-fold:.2f} {box.y:.2f} V {box.y+fold:.2f} H {box.x2:.2f}" fill="none" stroke="{t["stroke"]}" stroke-width="0.22"/>'
    )
    inner = Box(box.x + 0.6, box.y + fold * 0.5, box.w - 1.2, box.h - fold * 0.6)
    draw_fitted_text(c, inner, filename, max_pt=6.0, min_pt=4.4, max_lines=1, weight="600", color=t["title"])


def draw_crossbar_with_drivers(c: SciFigCanvas, box: Box, rows: int = 4, cols: int = 4, accent: str = "#C24E2D") -> None:
    """Dense crossbar array flanked by crisp vertical 'Input' driver and horizontal 'Output' ADC/mux bar."""
    in_w = max(3.6, box.w * 0.18)
    out_h = max(3.6, box.h * 0.18)
    arr_box = Box(box.x + in_w + 1.0, box.y, box.w - in_w - 1.0, box.h - out_h - 1.0)
    in_box = Box(box.x, arr_box.y, in_w, arr_box.h)
    out_box = Box(arr_box.x, arr_box.y2 + 1.0, arr_box.w, out_h)

    # Vertical Input driver strip
    c.raw(f'<rect x="{in_box.x:.2f}" y="{in_box.y:.2f}" width="{in_box.w:.2f}" height="{in_box.h:.2f}" rx="0.5" fill="#F9E7D2" stroke="#B47B1B" stroke-width="0.26"/>')
    c.text(in_box.cx + 0.7, in_box.cy, "Input", size_pt=5.6, weight="700", color="#734C0D", anchor="middle", rotate=-90.0)

    # Crossbar matrix
    c.memristor_crossbar_2d(arr_box.x, arr_box.y, arr_box.w, arr_box.h, rows=rows, cols=cols, accent=accent, bg_fill="#FFFFFF")

    # Horizontal Output ADC/Mux strip
    draw_autofit_box(c, out_box, "ADC · Shift-Add Output", tone="blue", rx=0.5, pad_x=0.6, pad_y=0.3, max_pt=5.8, min_pt=4.4, stroke_mm=0.26)

    # Short driver stub lines
    for r in range(rows):
        ry = arr_box.y + 2.4 + r * (arr_box.h - 4.8) / max(1, rows - 1)
        c.raw(f'<line x1="{in_box.x2:.2f}" y1="{ry:.2f}" x2="{arr_box.x:.2f}" y2="{ry:.2f}" stroke="#475569" stroke-width="0.24"/>')
    for ci in range(cols):
        cx = arr_box.x + 2.6 + ci * (arr_box.w - 5.2) / max(1, cols - 1)
        c.raw(f'<line x1="{cx:.2f}" y1="{arr_box.y2:.2f}" x2="{cx:.2f}" y2="{out_box.y:.2f}" stroke="#475569" stroke-width="0.24"/>')


def draw_delay_ring_reservoir(c: SciFigCanvas, box: Box, n_rings: int = 3, color: str = "#C24E2D") -> None:
    """Nature Electronics dynamic-memristor multi-channel fading-loop reservoir icon (3 parallel rings)."""
    rings = box.vstack([1] * n_rings, gap=1.2)
    for rb in rings:
        rx, ry = rb.w * 0.38, rb.h * 0.40
        cx, cy = rb.cx + 1.2, rb.cy
        # Memristor pill on left entry of ring
        c.raw(
            f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="none" stroke="{color}" stroke-width="0.34"/>'
            f'<rect x="{cx-rx-1.4:.2f}" y="{cy-1.1:.2f}" width="3.0" height="2.2" rx="0.8" fill="{color}" stroke="#7F2F18" stroke-width="0.22"/>'
        )
        # Virtual nodes distributed cleanly around ring
        for ang_deg in (45, 135, 225, 315):
            rad = math.radians(ang_deg)
            nx, ny = cx + rx * math.cos(rad), cy + ry * math.sin(rad)
            c.raw(
                f'<circle cx="{nx:.2f}" cy="{ny:.2f}" r="1.25" fill="#F9E5DE" stroke="{color}" stroke-width="0.26" stroke-dasharray="0.6,0.4"/>'
            )


def draw_wavy_arrow(
    c: SciFigCanvas,
    x1: float,
    y: float,
    x2: float,
    amp: float = 1.35,
    cycles: float = 2.5,
    color: str = "#C24E2D",
    width_mm: float = 0.38,
) -> None:
    """Clean continuous sinusoidal analogue signal arrow (Nature Electronics multi-channel style)."""
    mid = c._ensure_arrow(color)
    n_pts = 48
    wave_end = x2 - 2.6
    pts = []
    for i in range(n_pts + 1):
        u = i / n_pts
        px = x1 + u * (wave_end - x1)
        # Gentle envelope modulation so it looks like real physical signal rather than robotic sine
        env = 0.72 + 0.35 * math.sin(math.pi * u)
        py = y - amp * env * math.sin(2.0 * math.pi * cycles * u)
        pts.append((px, py))
    d = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts) + f" L {x2:.2f} {y:.2f}"
    c.raw(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width_mm:.2f}" stroke-linecap="round" marker-end="url(#{mid})"/>')


def draw_bit_chain_pills(c: SciFigCanvas, box: Box, bits: str = "01100", color: str = "#2B5B84") -> None:
    """Hexagonal / diamond-chain digital packet train (`0 1 1 0 0`) matching Nature Electronics style."""
    n = len(bits)
    pw = box.w / max(1, n)
    ph = min(box.h, pw * 0.85)
    y0 = box.cy - ph / 2
    for i, b in enumerate(bits):
        x0 = box.x + i * pw
        x1 = x0 + pw
        cut = pw * 0.22
        pts = (
            f"{x0:.2f},{box.cy:.2f} {x0+cut:.2f},{y0:.2f} {x1-cut:.2f},{y0:.2f} "
            f"{x1:.2f},{box.cy:.2f} {x1-cut:.2f},{y0+ph:.2f} {x0+cut:.2f},{y0+ph:.2f}"
        )
        c.raw(f'<polygon points="{pts}" fill="#EFF5FA" stroke="{color}" stroke-width="0.24" stroke-linejoin="round"/>')
        draw_fitted_text(c, Box(x0 + 0.3, y0 + 0.2, pw - 0.6, ph - 0.4), b, max_pt=6.2, min_pt=4.4, max_lines=1, weight="700", color=color)
