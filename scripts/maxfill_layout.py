#!/usr/bin/env python3
"""
True Two-Layer Max-Fill Auto-Packing Layout Engine (`maxfill_layout.py`).

Implements the exact user-specified human-crafted layout discipline:
  1. Draw an Outer Boundary Box `OuterBox(x, y, w, h)` defining the strict physical perimeter.
  2. Partition its inner area into tightly packed Inner Content Boxes for Text, Graphics,
     or Interleaved Text+Graphic slots.
  3. For EVERY text box: run a descending max-font solver (`max_pt` down by `0.2 pt`) across
     ALL balanced `Enter` (`\n`) multi-line partitions (1..4 lines), using exact TrueType ink
     bounding boxes — locking the LARGEST font size that fits inside the boundary without shrinking further.
  4. For EVERY graphic box: compute exact scale `s = min(inner.w / nat_w, inner.h / nat_h)` from
     the graphic's intrinsic bounding box `(0, 0, nat_w, nat_h)` so the graphic expands to fill
     95-100% of its inner box (never a tiny icon floating in a huge empty rectangle!).
  5. Optional X-Ray audit mode (`debug_bounds=True`) visualizes outer boundaries (cyan dashed)
     and inner content boxes (magenta dotted) with exact computed font size & fill ratio.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Sequence

from PIL import ImageFont

from svg_fig1_composer import SciFigCanvas, TONES

PT_TO_MM = 0.352777778
MM_TO_PT = 1.0 / PT_TO_MM
RENDER_PX_PER_MM = 12.0  # High-res TrueType measurement precision (~305 DPI)

def _mpl_font(filename: str) -> str:
    try:
        import matplotlib
        return str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / filename)
    except Exception:
        return ""


FONT_CANDIDATES = {
    "regular": [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        _mpl_font("DejaVuSans.ttf"),
    ],
    "bold": [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        _mpl_font("DejaVuSans-Bold.ttf"),
    ],
    "italic": [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "C:/Windows/Fonts/ariali.ttf",
        _mpl_font("DejaVuSans-Oblique.ttf"),
    ],
}


@lru_cache(maxsize=512)
def _load_font(weight: str, px_size: int) -> ImageFont.FreeTypeFont:
    key = "bold" if weight in ("600", "700", "bold") else "regular"
    idx = 1 if key == "bold" else 0
    for cand in FONT_CANDIDATES[key]:
        if not cand:
            continue
        p = Path(cand)
        if p.is_file():
            try:
                if p.suffix.lower() == ".ttc":
                    return ImageFont.truetype(str(p), size=max(6, px_size), index=idx)
                return ImageFont.truetype(str(p), size=max(6, px_size))
            except Exception:
                try:
                    return ImageFont.truetype(str(p), size=max(6, px_size))
                except Exception:
                    continue
    return ImageFont.load_default()


def measure_text_mm(text: str, size_pt: float, weight: str = "600") -> tuple[float, float]:
    """Measure true rendered width & cap-height in mm using real TrueType glyph metrics."""
    px = max(8, int(round(size_pt * PT_TO_MM * RENDER_PX_PER_MM)))
    font = _load_font(weight, px)
    # Strip lightweight _{sub} / ^{sup} markup for accurate visible ink width
    clean = text.replace("_{", "").replace("^{", "").replace("}", "")
    bbox = font.getbbox(clean or "Ag")
    w_px = max(1, bbox[2] - bbox[0])
    # Measure standard cap+descender height from reference "Ag"
    ref = font.getbbox("Ag")
    h_px = max(1, ref[3] - ref[1])
    # Slight 1.03 safety factor for Chrome SVG Helvetica kerning variance
    return (w_px / RENDER_PX_PER_MM) * 1.03, (h_px / RENDER_PX_PER_MM)


def generate_balanced_enter_wraps(text: str, max_lines: int = 4) -> list[list[str]]:
    """Generate clean candidate Enter (\n) line splits: respects manual \n AND tries 1..max_lines balanced wraps."""
    candidates: list[list[str]] = []
    if "\n" in text and max_lines > 1:
        manual = [ln.strip() for ln in text.split("\n") if ln.strip()]
        if manual:
            return [manual]
    words = text.replace("\n", " ").split()
    if not words:
        return [[""]]
    if len(words) == 1:
        return [words]

    # Always include 1-line candidate
    candidates.append([" ".join(words)])

    # DP balanced partition into k = 2..min(max_lines, len(words)) lines minimizing max line char length
    n = len(words)
    for k in range(2, min(max_lines, n) + 1):
        # dp[i][j] = (best_max_len, split_idx) for first i words in j lines
        INF = 10**9
        dp = [[(INF, -1) for _ in range(k + 1)] for _ in range(n + 1)]
        dp[0][0] = (0, -1)
        for j in range(1, k + 1):
            for i in range(j, n + 1):
                for p in range(j - 1, i):
                    line_len = len(" ".join(words[p:i]))
                    cost = max(dp[p][j - 1][0], line_len)
                    # Slight tie-breaker favoring balanced line lengths (avoid dangling 1-char orphans)
                    if cost < dp[i][j][0]:
                        dp[i][j] = (cost, p)
        # Reconstruct
        lines: list[str] = []
        cur = n
        for j in range(k, 0, -1):
            prev = dp[cur][j][1]
            if prev < 0:
                lines = []
                break
            lines.append(" ".join(words[prev:cur]))
            cur = prev
        if lines:
            lines.reverse()
            if lines not in candidates:
                candidates.append(lines)
    return candidates


@dataclass(frozen=True)
class FitResult:
    size_pt: float
    lines: list[str]
    ink_w_mm: float
    ink_h_mm: float
    fill_w: float
    fill_h: float


def solve_descending_max_font(
    text: str,
    box_w_mm: float,
    box_h_mm: float,
    max_pt: float = 24.0,
    min_pt: float = 4.2,
    weight: str = "600",
    line_spacing: float = 1.16,
    max_lines: int = 4,
) -> FitResult:
    """Strictly try font sizes from max_pt DOWNWARD across balanced Enter line wraps; stop at the LARGEST fit!"""
    wraps = generate_balanced_enter_wraps(text, max_lines=max_lines)
    best_result: FitResult | None = None

    # Sweep strictly from max_pt down in 0.25 pt increments — FIRST size that fits ANY balanced wrap WINS!
    steps = int(round((max_pt - min_pt) / 0.25)) + 1
    for s_idx in range(steps):
        pt = round(max_pt - s_idx * 0.25, 2)
        if pt < min_pt:
            break
        # Among wraps that fit at this maximum pt, pick the one with highest area balance (prefer fewer awkward breaks)
        fitting_at_pt: list[tuple[float, FitResult]] = []
        for lines in wraps:
            widths = [measure_text_mm(ln, pt, weight=weight)[0] for ln in lines]
            max_w = max(widths) if widths else 0.0
            single_h = pt * PT_TO_MM
            total_h = single_h * (1.0 + (len(lines) - 1) * line_spacing)
            if max_w <= box_w_mm and total_h <= box_h_mm:
                fw = max_w / max(1e-6, box_w_mm)
                fh = total_h / max(1e-6, box_h_mm)
                # Prefer highest tight fill utilization (and cleanest aspect match)
                score = min(fw, fh) + 0.35 * (fw * fh)
                fitting_at_pt.append(
                    (score, FitResult(pt, lines, max_w, total_h, fw, fh))
                )
        if fitting_at_pt:
            fitting_at_pt.sort(key=lambda item: item[0], reverse=True)
            return fitting_at_pt[0][1]

    # Fallback at min_pt (pick narrowest wrap)
    narrowest = min(wraps, key=lambda ls: max(measure_text_mm(ln, min_pt, weight=weight)[0] for ln in ls))
    max_w = max(measure_text_mm(ln, min_pt, weight=weight)[0] for ln in narrowest)
    total_h = min_pt * PT_TO_MM * (1.0 + (len(narrowest) - 1) * line_spacing)
    return FitResult(min_pt, narrowest, max_w, total_h, max_w / max(1e-6, box_w_mm), total_h / max(1e-6, box_h_mm))


@dataclass(frozen=True)
class Rect:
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

    def inset(self, pad_x: float, pad_y: float | None = None) -> "Rect":
        py = pad_x if pad_y is None else pad_y
        return Rect(self.x + pad_x, self.y + py, max(0.5, self.w - 2 * pad_x), max(0.5, self.h - 2 * py))

    def hsplit(self, ratios: Sequence[float], gap: float = 1.6) -> list["Rect"]:
        tot = sum(ratios)
        avail = max(0.5, self.w - gap * (len(ratios) - 1))
        out: list[Rect] = []
        cx = self.x
        for r in ratios:
            rw = avail * (r / tot)
            out.append(Rect(cx, self.y, rw, self.h))
            cx += rw + gap
        return out

    def vsplit(self, ratios: Sequence[float], gap: float = 1.4) -> list["Rect"]:
        tot = sum(ratios)
        avail = max(0.5, self.h - gap * (len(ratios) - 1))
        out: list[Rect] = []
        cy = self.y
        for r in ratios:
            rh = avail * (r / tot)
            out.append(Rect(self.x, cy, self.w, rh))
            cy += rh + gap
        return out


def draw_outer_boundary(
    canvas: SciFigCanvas,
    rect: Rect,
    tone: str = "slate",
    dashed: bool = False,
    fill_opacity: float = 1.0,
    fill_override: str | None = None,
    stroke_mm: float = 0.34,
    rx: float = 1.0,
    style: str = "card",
    debug_bounds: bool = False,
) -> Rect:
    """Layer 1: Define/draw the Outer Boundary perimeter.

    Supported `style` modes (Max-Fill v2 — Colab A100 DINOv2 Venue-Similarity Discovery):
      - `"open_nature"`: Invisible mathematical perimeter on pure white canvas (eliminates AI-slop
        box-in-box PowerPoint frames on Nature/Science/Photonics/Electronics multi-panel figures while
        keeping exact Max-Fill packing inside `rect`!). Visible only in `debug_bounds=True` X-ray mode.
      - `"hairline"`: Clean `#FFFFFF` fill + ultra-subtle `0.18 mm` neutral hairline (`#CBD5E1`) for
        delicate technical grouping without heavy tinted card clutter.
      - `"top_rule"`: Open white canvas with a crisp `0.50 mm` colored top editorial rule.
      - `"card"`: Classic filled+stroked container box (best reserved for genuine physical dies/chips
        or neural-network architectural blocks, NOT whole-figure panel wrappers).
      - `"none"`: Alias for `"open_nature"`.
    """
    t = TONES.get(tone, TONES["slate"])
    if style in ("open_nature", "none"):
        pass
    elif style == "hairline":
        fill = fill_override if fill_override is not None else "#FFFFFF"
        dash_attr = ' stroke-dasharray="1.6,1.0"' if dashed else ""
        canvas.raw(
            f'<rect x="{rect.x:.2f}" y="{rect.y:.2f}" width="{rect.w:.2f}" height="{rect.h:.2f}" rx="{rx:.2f}" '
            f'fill="{fill}" fill-opacity="{fill_opacity:.2f}" stroke="#CBD5E1" stroke-width="0.20"{dash_attr}/>'
        )
    elif style == "top_rule":
        canvas.raw(
            f'<line x1="{rect.x:.2f}" y1="{rect.y:.2f}" x2="{rect.x2:.2f}" y2="{rect.y:.2f}" '
            f'stroke="{t["stroke"]}" stroke-width="0.52" stroke-linecap="round"/>'
        )
    else:
        fill = fill_override if fill_override is not None else t["fill"]
        dash_attr = ' stroke-dasharray="1.8,1.1"' if dashed else ""
        canvas.raw(
            f'<rect x="{rect.x:.2f}" y="{rect.y:.2f}" width="{rect.w:.2f}" height="{rect.h:.2f}" rx="{rx:.2f}" '
            f'fill="{fill}" fill-opacity="{fill_opacity:.2f}" stroke="{t["stroke"]}" stroke-width="{stroke_mm:.2f}"{dash_attr}/>'
        )
    if debug_bounds:
        canvas.raw(
            f'<rect x="{rect.x-0.35:.2f}" y="{rect.y-0.35:.2f}" width="{rect.w+0.70:.2f}" height="{rect.h+0.70:.2f}" '
            f'rx="{rx:.2f}" fill="none" stroke="#0284C7" stroke-width="0.28" stroke-dasharray="1.2,0.8"/>'
        )
    return rect


def draw_open_panel_header(
    canvas: SciFigCanvas,
    outer: Rect,
    letter: str,
    title: str = "",
    header_h: float = 7.2,
    letter_pt: float = 12.0,
    title_pt: float = 10.5,
    tone: str = "slate",
    top_rule: bool = False,
    debug_bounds: bool = False,
) -> Rect:
    """Nature/Science/IEEE Open-Canvas panel header (zero outer box clutter + BIG zero-squint typography).

    Draws bold panel letter (`a`, `b`, ... at 11-12 pt) flush top-left of `outer` plus adaptive Max-Fill
    editorial title (9-10.5 pt), returning the remaining body `Rect` for schematics or embedded Matplotlib plots.
    """
    t = TONES.get(tone, TONES["slate"])
    if debug_bounds:
        draw_outer_boundary(canvas, outer, tone=tone, style="open_nature", debug_bounds=True)
    if top_rule:
        canvas.raw(
            f'<line x1="{outer.x:.2f}" y1="{outer.y:.2f}" x2="{outer.x2:.2f}" y2="{outer.y:.2f}" '
            f'stroke="{t["stroke"]}" stroke-width="0.45" stroke-opacity="0.75"/>'
        )
    baseline_y = outer.y + (5.4 if top_rule else 4.8)
    canvas.panel_label(letter, outer.x + 0.3, baseline_y, size_pt=letter_pt)
    if title:
        # Leave slightly wider clearance for "(a)" paren style vs bare "a"
        x_off = 9.2 if canvas.panel_style == "lower_paren" else 6.4
        title_box = Rect(outer.x + x_off, outer.y + (1.0 if top_rule else 0.4), max(4.0, outer.w - x_off - 0.4), header_h - 0.8)
        place_text_maxfill(
            canvas, title_box, title, max_pt=title_pt, min_pt=7.5, weight="700",
            color=t["title"], align="left", max_lines=1, debug_bounds=debug_bounds,
        )
    return Rect(outer.x, outer.y + header_h, outer.w, max(2.0, outer.h - header_h))


def draw_text_box_maxfill(
    canvas: SciFigCanvas,
    outer: Rect,
    text: str,
    tone: str = "blue",
    style: str = "card",
    dashed: bool = False,
    fill_override: str | None = None,
    pad_x: float = 1.4,
    pad_y: float = 1.1,
    max_pt: float = 20.0,
    min_pt: float = 7.5,
    weight: str = "700",
    color_override: str | None = None,
    align: str = "center",
    max_lines: int = 3,
    line_spacing: float = 1.14,
    rx: float = 1.2,
    stroke_mm: float = 0.46,
    debug_bounds: bool = False,
) -> FitResult:
    """Two-layer Big-Font Text Box: Outer Boundary `outer` -> Inner Text Box -> Descending max-font + Enter wrap!"""
    t = TONES.get(tone, TONES["blue"])
    draw_outer_boundary(
        canvas, outer, tone=tone, dashed=dashed, fill_override=fill_override,
        stroke_mm=stroke_mm, rx=rx, style=style, debug_bounds=debug_bounds,
    )
    inner = outer.inset(pad_x, pad_y)
    return place_text_maxfill(
        canvas, inner, text, max_pt=max_pt, min_pt=min_pt, weight=weight,
        color=color_override or t["title"], align=align, line_spacing=line_spacing,
        max_lines=max_lines, debug_bounds=debug_bounds,
    )


def audit_svg_typography(svg_path: str | Path) -> dict[str, float | int]:
    """Measure real rendered SVG `<text>` font sizes in pt (ignoring canonical module internal scaled glyphs)."""
    import re
    import statistics

    txt = Path(svg_path).read_text(encoding="utf-8")
    pts: list[float] = []
    for m in re.finditer(r'<text\b[^>]*font-size="([0-9.]+)"', txt):
        val_mm = float(m.group(1))
        # SciFigCanvas emits real mm font-size (typically 1.6..8.5 mm -> 4.5..24 pt); scaled canonical modules use raw unit coords
        if 0.6 <= val_mm <= 9.0:
            pts.append(val_mm * MM_TO_PT)
    if not pts:
        return {"count": 0, "min_pt": 0.0, "p15_pt": 0.0, "median_pt": 0.0, "max_pt": 0.0}
    pts.sort()
    p15 = pts[max(0, int(len(pts) * 0.15))]
    return {
        "count": len(pts),
        "min_pt": round(pts[0], 2),
        "p15_pt": round(p15, 2),
        "median_pt": round(statistics.median(pts), 2),
        "max_pt": round(pts[-1], 2),
    }


def place_plot_maxfill(
    canvas: SciFigCanvas,
    inner: Rect,
    png_path: str | Path,
    fill_ratio: float = 0.99,
    border_color: str = "",
    preserve_aspect: str = "xMidYMid meet",
    debug_bounds: bool = False,
) -> Rect:
    """Layer 2 (Quantitative Plot Box): Embed a crisp 300-600 DPI pub_style Matplotlib plot into `inner`."""
    pad_x = inner.w * (1.0 - fill_ratio) * 0.5
    pad_y = inner.h * (1.0 - fill_ratio) * 0.5
    slot = Rect(inner.x + pad_x, inner.y + pad_y, inner.w - 2 * pad_x, inner.h - 2 * pad_y)
    if debug_bounds:
        canvas.raw(
            f'<rect x="{inner.x:.2f}" y="{inner.y:.2f}" width="{inner.w:.2f}" height="{inner.h:.2f}" '
            f'fill="#7C3AED" fill-opacity="0.06" stroke="#7C3AED" stroke-width="0.22" stroke-dasharray="0.7,0.6"/>'
        )
    canvas.embed_png(slot.x, slot.y, slot.w, slot.h, png_path, border_color=border_color, preserve_aspect=preserve_aspect)
    return slot


def place_text_maxfill(
    canvas: SciFigCanvas,
    inner: Rect,
    text: str,
    max_pt: float = 22.0,
    min_pt: float = 4.5,
    weight: str = "700",
    color: str = "#0F172A",
    align: str = "center",
    italic: bool = False,
    line_spacing: float = 1.15,
    max_lines: int = 4,
    debug_bounds: bool = False,
) -> FitResult:
    """Layer 2 (Text Box): Place text at the MAXIMUM descending font size + smart Enter wraps inside `inner`."""
    fit = solve_descending_max_font(
        text, inner.w, inner.h, max_pt=max_pt, min_pt=min_pt,
        weight=weight, line_spacing=line_spacing, max_lines=max_lines,
    )
    if debug_bounds:
        canvas.raw(
            f'<rect x="{inner.x:.2f}" y="{inner.y:.2f}" width="{inner.w:.2f}" height="{inner.h:.2f}" '
            f'fill="#EC4899" fill-opacity="0.06" stroke="#DB2777" stroke-width="0.22" stroke-dasharray="0.7,0.6"/>'
        )
    n = len(fit.lines)
    lh_mm = fit.size_pt * PT_TO_MM * line_spacing
    cap_mm = fit.size_pt * PT_TO_MM * 0.74
    block_h = cap_mm + (n - 1) * lh_mm
    first_baseline = inner.y + (inner.h - block_h) * 0.5 + cap_mm
    anchor = {"left": "start", "center": "middle", "right": "end"}.get(align, "middle")
    tx = inner.x if align == "left" else (inner.x2 if align == "right" else inner.cx)
    for i, ln in enumerate(fit.lines):
        canvas.text(
            tx, first_baseline + i * lh_mm, ln,
            size_pt=fit.size_pt, weight=weight, color=color, anchor=anchor, italic=italic,
        )
    if debug_bounds:
        # Tiny corner annotation showing exact fitted max font size!
        canvas.text(inner.x2 - 0.5, inner.y + 2.0, f"{fit.size_pt:.1f}pt", size_pt=3.6, weight="700", color="#BE185D", anchor="end")
    return fit


def place_graphic_maxfill(
    canvas: SciFigCanvas,
    inner: Rect,
    nat_w: float,
    nat_h: float,
    svg_inner: str,
    fill_ratio: float = 0.98,
    debug_bounds: bool = False,
) -> float:
    """Layer 2 (Graphic Box): Scale an intrinsic `(0..nat_w, 0..nat_h)` vector module UP to fill `inner` completely!"""
    s = min((inner.w * fill_ratio) / max(1e-6, nat_w), (inner.h * fill_ratio) / max(1e-6, nat_h))
    rw, rh = nat_w * s, nat_h * s
    tx = inner.x + (inner.w - rw) * 0.5
    ty = inner.y + (inner.h - rh) * 0.5
    if debug_bounds:
        canvas.raw(
            f'<rect x="{inner.x:.2f}" y="{inner.y:.2f}" width="{inner.w:.2f}" height="{inner.h:.2f}" '
            f'fill="#0D9488" fill-opacity="0.06" stroke="#0D9488" stroke-width="0.22" stroke-dasharray="0.7,0.6"/>'
        )
    canvas.raw(f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})">{svg_inner}</g>')
    if debug_bounds:
        cov = max(rw / max(1e-6, inner.w), rh / max(1e-6, inner.h)) * 100.0
        canvas.text(inner.x2 - 0.5, inner.y2 - 0.6, f"×{s:.2f} ({cov:.0f}%)", size_pt=3.5, weight="700", color="#0F766E", anchor="end")
    return s


def draw_interleaved_module(
    canvas: SciFigCanvas,
    outer: Rect,
    title: str,
    graphic: tuple[float, float, str],
    layout: str = "graphic_left",
    split: tuple[float, float] = (0.48, 0.52),
    tone: str = "blue",
    dashed: bool = False,
    fill_override: str | None = "#FFFFFF",
    style: str = "card",
    pad: float = 1.5,
    max_pt: float = 16.0,
    debug_bounds: bool = False,
) -> FitResult:
    """Complete Two-Layer Interleaved Box: Outer Boundary -> Inner Graphic Box (max-scaled) + Inner Text Box (max-font + Enter)."""
    t = TONES.get(tone, TONES["blue"])
    draw_outer_boundary(
        canvas, outer, tone=tone, dashed=dashed, fill_override=fill_override, style=style, debug_bounds=debug_bounds,
    )
    inner = outer.inset(pad)
    nat_w, nat_h, svg_inner = graphic
    if layout == "graphic_left":
        g_box, t_box = inner.hsplit(split, gap=1.4)
    elif layout == "graphic_right":
        t_box, g_box = inner.hsplit(split, gap=1.4)
    elif layout == "graphic_top":
        g_box, t_box = inner.vsplit(split, gap=1.2)
    else:  # graphic_bottom
        t_box, g_box = inner.vsplit(split, gap=1.2)
    place_graphic_maxfill(canvas, g_box, nat_w, nat_h, svg_inner, debug_bounds=debug_bounds)
    return place_text_maxfill(
        canvas, t_box, title, max_pt=max_pt, min_pt=4.5, weight="700",
        color=t["title"], align="center", debug_bounds=debug_bounds,
    )


# ==============================================================================
# v3.1 Asymmetric Editorial Hero Grid Layouts (Breaks the 2x2 Template Habit!)
# ==============================================================================

def layout_hero_left_stack_right(
    page: Rect,
    hero_ratio: float = 0.56,
    n_right: int = 3,
    right_ratios: Sequence[float] | None = None,
    gap_x: float = 3.8,
    gap_y: float = 2.6,
) -> dict[str, Rect]:
    """Nature/Science classic: tall full-height Hero architecture/chip panel on left (`a`), stacked panels on right (`b,c[,d]`)."""
    hero, right_col = page.hsplit([hero_ratio, 1.0 - hero_ratio], gap=gap_x)
    ratios = list(right_ratios) if right_ratios is not None else [1.0] * max(1, n_right)
    r_panels = right_col.vsplit(ratios, gap=gap_y)
    out = {"a": hero}
    for idx, rr in enumerate(r_panels):
        out[chr(ord("b") + idx)] = rr
    return out


def layout_top_panorama_bottom_triple(
    page: Rect,
    top_ratio: float = 0.54,
    bot_ratios: Sequence[float] = (0.33, 0.34, 0.33),
    gap_x: float = 3.2,
    gap_y: float = 3.0,
) -> dict[str, Rect]:
    """ISSCC / NeurIPS / CVPR panoramic Hero pipeline across full top width (`a`) + 3 side-by-side detail/data panels (`b,c,d`)."""
    top_r, bot_r = page.vsplit([top_ratio, 1.0 - top_ratio], gap=gap_y)
    bs = bot_r.hsplit(bot_ratios, gap=gap_x)
    out = {"a": top_r}
    for idx, rr in enumerate(bs):
        out[chr(ord("b") + idx)] = rr
    return out


def layout_hero_top_asymmetric_bottom(
    page: Rect,
    top_ratio: float = 0.56,
    bot_ratios: Sequence[float] = (0.58, 0.42),
    gap_x: float = 3.6,
    gap_y: float = 3.0,
) -> dict[str, Rect]:
    """Panoramic top Hero architecture (`a`) + asymmetric zoom-in schematic (`b`, wide) & KPI benchmark plot (`c`, compact)."""
    top_r, bot_r = page.vsplit([top_ratio, 1.0 - top_ratio], gap=gap_y)
    pb, pc = bot_r.hsplit(bot_ratios, gap=gap_x)
    return {"a": top_r, "b": pb, "c": pc}


def layout_mosaic_nature_5panel(
    page: Rect,
    left_ratio: float = 0.48,
    left_v: Sequence[float] = (0.60, 0.40),
    right_v: Sequence[float] = (0.36, 0.30, 0.34),
    gap_x: float = 3.4,
    gap_y: float = 2.8,
) -> dict[str, Rect]:
    """True Nature Electronics/Photonics 5-panel asymmetric editorial mosaic (`a,d` left unequal; `b,c,e` right 3-stack)."""
    left_col, right_col = page.hsplit([left_ratio, 1.0 - left_ratio], gap=gap_x)
    pa, pd = left_col.vsplit(left_v, gap=gap_y)
    pb, pc, pe = right_col.vsplit(right_v, gap=gap_y)
    return {"a": pa, "b": pb, "c": pc, "d": pd, "e": pe}


def layout_triple_column_center_hero(
    page: Rect,
    col_ratios: Sequence[float] = (0.27, 0.46, 0.27),
    left_v: Sequence[float] = (0.50, 0.50),
    right_v: Sequence[float] = (0.50, 0.50),
    gap_x: float = 3.2,
    gap_y: float = 2.8,
) -> dict[str, Rect]:
    """Encoder-Core-Telemetry 3-column editorial layout: left inputs (`a,b`), full-height center Hero (`c`), right metrics (`d,e`)."""
    c_l, c_m, c_r = page.hsplit(col_ratios, gap=gap_x)
    pa, pb = c_l.vsplit(left_v, gap=gap_y)
    pd, pe = c_r.vsplit(right_v, gap=gap_y)
    return {"a": pa, "b": pb, "c": c_m, "d": pd, "e": pe}


# ==============================================================================
# v3.1 Frameless Text-Diagram Interleaving Primitives (Zero Rounded-Box Bloat!)
# ==============================================================================

def draw_leader_callout(
    canvas: SciFigCanvas,
    anchor_pt: tuple[float, float],
    label_rect: Rect,
    text: str,
    color: str = "#1B3B5A",
    elbow_pt: tuple[float, float] | None = None,
    max_pt: float = 11.2,
    min_pt: float = 8.4,
    align: str = "left",
    attach: str = "auto",
    weight: str = "700",
    dot_r: float = 0.85,
    stroke_mm: float = 0.48,
    max_lines: int = 2,
    debug_bounds: bool = False,
) -> FitResult:
    """Frameless scientific leader callout: crisp pointer line + anchor dot + big Max-Fill text (never crosses text!)."""
    ax, ay = anchor_pt
    # Auto-pick the nearest perimeter side of label_rect facing anchor_pt so the leader line NEVER crosses text!
    side = attach
    if side == "auto":
        if ay < label_rect.y - 1.0:
            side = "top"
        elif ay > label_rect.y2 + 1.0:
            side = "bottom"
        elif ax < label_rect.x:
            side = "left"
        else:
            side = "right"
    if side == "top":
        tx, ty = label_rect.cx, label_rect.y - 0.8
    elif side == "bottom":
        tx, ty = label_rect.cx, label_rect.y2 + 0.8
    elif side == "left":
        tx, ty = label_rect.x - 0.9, label_rect.cy
    else:  # right
        tx, ty = label_rect.x2 + 0.9, label_rect.cy

    if elbow_pt is not None:
        ex, ey = elbow_pt
        d = f"M {ax:.2f},{ay:.2f} L {ex:.2f},{ey:.2f} L {tx:.2f},{ty:.2f}"
    else:
        d = f"M {ax:.2f},{ay:.2f} L {tx:.2f},{ty:.2f}"
    canvas.raw(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke_mm:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    if dot_r > 0:
        canvas.raw(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="{dot_r:.2f}" fill="{color}" stroke="#FFFFFF" stroke-width="0.30"/>')
    return place_text_maxfill(
        canvas, label_rect, text, max_pt=max_pt, min_pt=min_pt, weight=weight,
        color=color, align=align, max_lines=max_lines, debug_bounds=debug_bounds,
    )


def draw_bus_label(
    canvas: SciFigCanvas,
    p1: tuple[float, float],
    p2: tuple[float, float],
    label: str,
    color: str = "#1B3B5A",
    width_mm: float = 1.05,
    label_above: bool = True,
    label_h: float = 5.4,
    max_pt: float = 10.2,
    min_pt: float = 8.0,
    double_arrow: bool = False,
    slash_tick: bool = True,
    dashed: bool = False,
    debug_bounds: bool = False,
) -> FitResult:
    """Authentic VLSI bus / neural tensor highway with diagonal bit-width slash tick & interleaved frameless big text."""
    canvas.wire([p1, p2], color=color, width_mm=width_mm, arrow_end=True, arrow_start=double_arrow, dashed=dashed)
    mx, my = (p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    seg_len = max(6.0, math.hypot(dx, dy))
    if slash_tick:
        canvas.raw(
            f'<line x1="{mx-1.2:.2f}" y1="{my+1.8:.2f}" x2="{mx+1.2:.2f}" y2="{my-1.8:.2f}" '
            f'stroke="{color}" stroke-width="0.52" stroke-linecap="round"/>'
        )
    if abs(dx) >= abs(dy):
        lw = max(14.0, seg_len * 0.96)
        ly = my - label_h - 1.2 if label_above else my + 1.4
        r = Rect(mx - lw * 0.5, ly, lw, label_h)
        align = "center"
    else:
        lw = 24.0
        lx = mx + 2.0 if label_above else mx - lw - 2.0
        r = Rect(lx, my - label_h * 0.5, lw, label_h)
        align = "left" if label_above else "right"
    return place_text_maxfill(
        canvas, r, label, max_pt=max_pt, min_pt=min_pt, weight="700",
        color=color, align=align, max_lines=1, debug_bounds=debug_bounds,
    )


def draw_frameless_tag(
    canvas: SciFigCanvas,
    outer: Rect,
    text: str,
    tone: str = "blue",
    accent_side: str = "left",
    tint: bool = True,
    max_pt: float = 11.2,
    min_pt: float = 8.2,
    align: str = "left",
    max_lines: int = 2,
    debug_bounds: bool = False,
) -> FitResult:
    """Editorial left/top accent-bar callout tag — replaces clunky rounded cards for annotations & KPI callouts."""
    t = TONES.get(tone, TONES["blue"])
    if tint:
        canvas.raw(f'<rect x="{outer.x:.2f}" y="{outer.y:.2f}" width="{outer.w:.2f}" height="{outer.h:.2f}" rx="0.6" fill="{t["fill"]}" fill-opacity="0.72"/>')
    if accent_side == "left":
        canvas.raw(f'<rect x="{outer.x:.2f}" y="{outer.y:.2f}" width="1.10" height="{outer.h:.2f}" rx="0.4" fill="{t["stroke"]}"/>')
        inner = Rect(outer.x + 2.2, outer.y + 0.6, max(2.0, outer.w - 3.0), max(2.0, outer.h - 1.2))
    else:
        canvas.raw(f'<rect x="{outer.x:.2f}" y="{outer.y:.2f}" width="{outer.w:.2f}" height="0.95" rx="0.4" fill="{t["stroke"]}"/>')
        inner = Rect(outer.x + 0.8, outer.y + 1.8, max(2.0, outer.w - 1.6), max(2.0, outer.h - 2.4))
    return place_text_maxfill(
        canvas, inner, text, max_pt=max_pt, min_pt=min_pt, weight="700",
        color=t["title"], align=align, max_lines=max_lines, debug_bounds=debug_bounds,
    )
