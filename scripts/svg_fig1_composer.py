#!/usr/bin/env python3
"""
Vector Publication Figure 1 Composer (Engineering, Chips, Semiconductors, Photonics & Instruments).

Generates Adobe Illustrator-grade editable SVG + true-vector PDF (via headless Chrome)
+ crisp 300/600 DPI PNG previews (via Ghostscript), with millimeter-exact journal
column geometry, restrained academic palettes, technical CAD/IC/optical/AFM vector
primitives, and zero "AI slop" styling (no neon glows, no drop shadows, no garbled text).
"""

from __future__ import annotations

import base64
import html as html_lib
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Sequence

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def _find_chrome_bin() -> str | None:
    """Locate Chrome/Chromium/Edge across macOS, Linux (including CI), and Windows."""
    env_bin = os.environ.get("SCI_FIG_CHROME")
    if env_bin and Path(env_bin).exists():
        return env_bin
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    ]
    for cand in candidates:
        if Path(cand).exists():
            return cand
    return None

# Physical conversion: 1 mm = 3.7795275591 CSS px (96 dpi)
MM_TO_PX = 96.0 / 25.4
PT_TO_MM = 25.4 / 72.0

VENUE_WIDTHS_MM: dict[str, dict[str, float]] = {
    "nature": {"single": 89.0, "1.5col": 120.0, "double": 183.0},
    "science": {"single": 55.0, "1.5col": 120.0, "double": 184.0},
    "tpami": {"single": 88.9, "1.5col": 135.0, "double": 181.8},
    "iclr": {"single": 139.7, "1.5col": 139.7, "double": 139.7},
    "ieee_chip": {"single": 88.9, "1.5col": 135.0, "double": 181.8},
}

VENUE_TYPOGRAPHY: dict[str, dict[str, str]] = {
    "nature": {"font": "Helvetica, Arial, sans-serif", "panel_style": "lower_bold"},
    "science": {"font": "Helvetica, Arial, sans-serif", "panel_style": "upper_bold"},
    "tpami": {"font": "Times New Roman, STIXGeneral, Georgia, serif", "panel_style": "lower_paren"},
    "iclr": {"font": "Helvetica, Arial, sans-serif", "panel_style": "lower_paren"},
    "ieee_chip": {"font": "Helvetica, Arial, sans-serif", "panel_style": "lower_paren"},
}

# Restrained, publication-authentic semantic tonal tokens (calibrated against top-venue corpus)
TONES: dict[str, dict[str, str]] = {
    "neutral": {"fill": "#F7F8FA", "stroke": "#475569", "title": "#0F172A", "sub": "#475569", "band": "#E2E8F0"},
    "slate":   {"fill": "#F1F5F9", "stroke": "#334155", "title": "#0F172A", "sub": "#475569", "band": "#CBD5E1"},
    "blue":    {"fill": "#EFF5FA", "stroke": "#2B5B84", "title": "#1B3B5A", "sub": "#3B6488", "band": "#D6E6F2"},
    "teal":    {"fill": "#EEF7F6", "stroke": "#247A78", "title": "#144D4C", "sub": "#2F6F6D", "band": "#CFEAE8"},
    "vermilion": {"fill": "#FDF3EF", "stroke": "#C24E2D", "title": "#7F2F18", "sub": "#9C4228", "band": "#F6D9CE"},
    "amber":   {"fill": "#FCF7EC", "stroke": "#B47B1B", "title": "#734C0D", "sub": "#8A621B", "band": "#F2E2BC"},
    "plum":    {"fill": "#F6F2F8", "stroke": "#6E4B8A", "title": "#452C5A", "sub": "#63467C", "band": "#E4D7EE"},
    "sage":    {"fill": "#F1F7F2", "stroke": "#3F7A52", "title": "#234C31", "sub": "#3C6B4C", "band": "#D5E8DA"},
    "white":   {"fill": "#FFFFFF", "stroke": "#64748B", "title": "#0F172A", "sub": "#475569", "band": "#F1F5F9"},
}


def _esc(text: str) -> str:
    return html_lib.escape(str(text), quote=True)


def format_rich_text(text: str, base_font_mm: float) -> str:
    """
    Convert lightweight scientific shorthand into crisp SVG <tspan> runs:
      - `_{sub}` -> subscript
      - `^{sup}` -> superscript
    Example: "ΔV_{th} (nV·Hz^{-1/2})"
    """
    sub_sz = base_font_mm * 0.72
    dy_sub = base_font_mm * 0.28
    dy_sup = -base_font_mm * 0.34
    tokens = re.split(r"(_\{[^}]+\}|\^\{[^}]+\})", str(text))
    parts: list[str] = []
    need_reset = 0.0
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("_{") and tok.endswith("}"):
            inner = _esc(tok[2:-1])
            parts.append(f'<tspan dy="{dy_sub - need_reset:.3f}" font-size="{sub_sz:.3f}">{inner}</tspan>')
            need_reset = dy_sub
        elif tok.startswith("^{") and tok.endswith("}"):
            inner = _esc(tok[2:-1])
            parts.append(f'<tspan dy="{dy_sup - need_reset:.3f}" font-size="{sub_sz:.3f}">{inner}</tspan>')
            need_reset = dy_sup
        else:
            esc_t = _esc(tok)
            if abs(need_reset) > 1e-4:
                parts.append(f'<tspan dy="{-need_reset:.3f}">{esc_t}</tspan>')
                need_reset = 0.0
            else:
                parts.append(esc_t)
    return "".join(parts)


class SciFigCanvas:
    """Millimeter-exact vector canvas for publication-grade Fig. 1 diagrams."""

    def __init__(
        self,
        width_mm: float = 183.0,
        height_mm: float = 115.0,
        venue: str = "nature",
        bg: str = "#FFFFFF",
    ) -> None:
        self.width_mm = float(width_mm)
        self.height_mm = float(height_mm)
        self.venue = venue.lower()
        typo = VENUE_TYPOGRAPHY.get(self.venue, VENUE_TYPOGRAPHY["nature"])
        self.font = typo["font"]
        self.panel_style = typo["panel_style"]
        self.bg = bg
        self._defs: list[str] = []
        self._body: list[str] = []
        self._markers_added: set[str] = set()
        self._init_default_defs()

    @classmethod
    def for_venue(cls, venue: str = "nature", cols: str = "double", height_mm: float = 110.0) -> "SciFigCanvas":
        w = VENUE_WIDTHS_MM.get(venue.lower(), VENUE_WIDTHS_MM["nature"]).get(cols, 183.0)
        return cls(width_mm=w, height_mm=height_mm, venue=venue)

    def _init_default_defs(self) -> None:
        # Subtle architectural/semiconductor material hatch patterns (CAD-authentic)
        self._defs.append(
            '<pattern id="hatch_si" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="2.2" height="2.2" fill="#DCE3EC"/>'
            '<line x1="0" y1="0" x2="0" y2="2.2" stroke="#94A3B8" stroke-width="0.35"/>'
            "</pattern>"
        )
        self._defs.append(
            '<pattern id="hatch_oxide" width="2.0" height="2.0" patternUnits="userSpaceOnUse">'
            '<rect width="2.0" height="2.0" fill="#EFF5FA"/>'
            '<circle cx="1.0" cy="1.0" r="0.22" fill="#93B4D2"/>'
            "</pattern>"
        )
        self._defs.append(
            '<pattern id="hatch_metal" width="2.4" height="2.4" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
            '<rect width="2.4" height="2.4" fill="#F3E5C2"/>'
            '<line x1="0" y1="0" x2="0" y2="2.4" stroke="#C49A3A" stroke-width="0.35"/>'
            "</pattern>"
        )
        # Ensure base dark arrow marker
        self._ensure_arrow("#1E293B")

    def _ensure_arrow(self, color: str) -> str:
        safe = re.sub(r"[^a-zA-Z0-9]", "", color)
        mid = f"arr_{safe}"
        if mid not in self._markers_added:
            self._markers_added.add(mid)
            self._defs.append(
                f'<marker id="{mid}" viewBox="0 0 10 8" refX="8.2" refY="4" '
                f'markerWidth="4.6" markerHeight="3.8" orient="auto-start-reverse">'
                f'<path d="M 0.5 0.8 L 9.2 4 L 0.5 7.2 L 2.2 4 z" fill="{color}"/>'
                f"</marker>"
            )
        return mid

    def raw(self, svg_fragment: str) -> None:
        self._body.append(svg_fragment)

    def add_def(self, def_fragment: str) -> None:
        self._defs.append(def_fragment)

    # ---- Typography & Panel Labels ----
    def panel_label(self, letter: str, x: float, y: float, size_pt: float = 8.5) -> None:
        if self.panel_style == "lower_bold":
            txt = letter.lower()
            weight = "700"
        elif self.panel_style == "upper_bold":
            txt = letter.upper()
            weight = "700"
        elif self.panel_style == "lower_paren":
            txt = f"({letter.lower()})"
            weight = "700"
        else:
            txt = letter
            weight = "700"
        fs_mm = size_pt * PT_TO_MM
        self._body.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="{self.font}" font-size="{fs_mm:.3f}" '
            f'font-weight="{weight}" fill="#0F172A">{_esc(txt)}</text>'
        )

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size_pt: float = 6.5,
        weight: str = "400",
        color: str = "#1E293B",
        anchor: str = "start",
        italic: bool = False,
        rotate: float = 0.0,
    ) -> None:
        fs_mm = size_pt * PT_TO_MM
        style_it = ' font-style="italic"' if italic else ""
        tf = f' transform="rotate({rotate:.1f} {x:.2f} {y:.2f})"' if abs(rotate) > 1e-3 else ""
        inner = format_rich_text(content, fs_mm)
        self._body.append(
            f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-family="{self.font}" '
            f'font-size="{fs_mm:.3f}" font-weight="{weight}" fill="{color}"{style_it}{tf}>{inner}</text>'
        )

    def panel_subtitle(self, x: float, y: float, content: str, size_pt: float = 7.0) -> None:
        self.text(x, y, content, size_pt=size_pt, weight="600", color="#1E293B", anchor="start")

    # ---- Clean Structural Containers ----
    def group_zone(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str = "",
        fill: str = "#F8FAFC",
        stroke: str = "#94A3B8",
        dashed: bool = True,
        rx: float = 1.6,
        label_pos: str = "top_left",
    ) -> None:
        da = ' stroke-dasharray="1.6,1.2"' if dashed else ""
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.28"{da}/>'
        )
        if label:
            lx = x + 2.2 if label_pos == "top_left" else x + w / 2
            anc = "start" if label_pos == "top_left" else "middle"
            self.text(lx, y + 3.4, label, size_pt=6.0, weight="600", color="#475569", anchor=anc)

    def module_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        subtitle: str = "",
        tone: str = "neutral",
        rx: float = 1.2,
        header_band: bool = False,
        left_stripe: bool = False,
        title_pt: float = 6.5,
        sub_pt: float = 5.6,
        stroke_mm: float = 0.30,
    ) -> None:
        t = TONES.get(tone, TONES["neutral"])
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
            f'fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="{stroke_mm:.2f}"/>'
        )
        if header_band and h >= 8.0:
            bh = min(4.8, h * 0.36)
            self._body.append(
                f'<path d="M {x+rx:.2f} {y:.2f} H {x+w-rx:.2f} Q {x+w:.2f} {y:.2f} {x+w:.2f} {y+rx:.2f} '
                f'V {y+bh:.2f} H {x:.2f} V {y+rx:.2f} Q {x:.2f} {y:.2f} {x+rx:.2f} {y:.2f} Z" '
                f'fill="{t["band"]}" stroke="none"/>'
            )
            self._body.append(
                f'<line x1="{x:.2f}" y1="{y+bh:.2f}" x2="{x+w:.2f}" y2="{y+bh:.2f}" '
                f'stroke="{t["stroke"]}" stroke-width="0.22" stroke-opacity="0.6"/>'
            )
            self.text(x + w / 2, y + bh * 0.68, title, size_pt=title_pt, weight="600", color=t["title"], anchor="middle")
            if subtitle:
                lines = subtitle.split("\n")
                cy = y + bh + (h - bh) / 2 - (len(lines) - 1) * 1.45 + 0.9
                for i, ln in enumerate(lines):
                    self.text(x + w / 2, cy + i * 2.9, ln, size_pt=sub_pt, weight="400", color=t["sub"], anchor="middle")
            return

        if left_stripe:
            self._body.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="1.15" height="{h:.2f}" rx="0.5" fill="{t["stroke"]}"/>'
            )

        cx = x + w / 2 + (0.4 if left_stripe else 0.0)
        if subtitle:
            lines = subtitle.split("\n")
            block_h = 2.6 + len(lines) * 2.5
            ty = y + (h - block_h) / 2 + 2.1
            self.text(cx, ty, title, size_pt=title_pt, weight="600", color=t["title"], anchor="middle")
            for i, ln in enumerate(lines):
                self.text(cx, ty + 2.9 + i * 2.5, ln, size_pt=sub_pt, weight="400", color=t["sub"], anchor="middle")
        else:
            lines = title.split("\n")
            ty = y + h / 2 - (len(lines) - 1) * 1.35 + 0.85
            for i, ln in enumerate(lines):
                self.text(cx, ty + i * 2.7, ln, size_pt=title_pt, weight="600", color=t["title"], anchor="middle")

    # ---- Orthogonal & Curved Precision Routing ----
    def wire(
        self,
        points: Sequence[tuple[float, float]],
        color: str = "#334155",
        width_mm: float = 0.34,
        arrow_end: bool = True,
        arrow_start: bool = False,
        dashed: bool = False,
        corner_r: float = 1.2,
        label: str = "",
        label_offset: tuple[float, float] = (0.0, -1.4),
        label_pt: float = 5.5,
    ) -> None:
        if len(points) < 2:
            return
        mid = self._ensure_arrow(color) if (arrow_end or arrow_start) else ""
        # Build rounded polyline path
        d_parts = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
        for i in range(1, len(points) - 1):
            p0, p1, p2 = points[i - 1], points[i], points[i + 1]
            v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
            v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
            l1 = math.hypot(v1x, v1y)
            l2 = math.hypot(v2x, v2y)
            r = min(corner_r, l1 * 0.4, l2 * 0.4)
            if r > 0.15:
                a_x, a_y = p1[0] - v1x / l1 * r, p1[1] - v1y / l1 * r
                b_x, b_y = p1[0] + v2x / l2 * r, p1[1] + v2y / l2 * r
                d_parts.append(f"L {a_x:.2f} {a_y:.2f} Q {p1[0]:.2f} {p1[1]:.2f} {b_x:.2f} {b_y:.2f}")
            else:
                d_parts.append(f"L {p1[0]:.2f} {p1[1]:.2f}")
        d_parts.append(f"L {points[-1][0]:.2f} {points[-1][1]:.2f}")

        attrs = [
            f'd="{" ".join(d_parts)}"',
            'fill="none"',
            f'stroke="{color}"',
            f'stroke-width="{width_mm:.2f}"',
            'stroke-linecap="round"',
            'stroke-linejoin="round"',
        ]
        if dashed:
            attrs.append('stroke-dasharray="1.4,1.0"')
        if arrow_end:
            attrs.append(f'marker-end="url(#{mid})"')
        if arrow_start:
            attrs.append(f'marker-start="url(#{mid})"')
        self._body.append(f'<path {" ".join(attrs)}/>')

        if label:
            # Place label near midpoint of longest segment with crisp wire-break cutout
            best_seg = max(
                range(len(points) - 1),
                key=lambda k: math.hypot(points[k + 1][0] - points[k][0], points[k + 1][1] - points[k][1]),
            )
            mx = (points[best_seg][0] + points[best_seg + 1][0]) / 2 + label_offset[0]
            my = (points[best_seg][1] + points[best_seg + 1][1]) / 2 + label_offset[1]
            self.text(mx, my, label, size_pt=label_pt, weight="500", color=color, anchor="middle")

    def wire_break_label(
        self,
        x: float,
        y: float,
        content: str,
        color: str = "#1E293B",
        size_pt: float = 5.6,
        bg: str = "#FFFFFF",
        pad_x: float = 1.2,
        pad_y: float = 0.7,
        italic: bool = True,
    ) -> None:
        """Nature-style inline wire-break label: cleanly breaks a routing stroke around a signal variable."""
        est_w = max(2.8, len(re.sub(r"[_^{}]", "", content)) * (size_pt * PT_TO_MM * 0.56)) + 2 * pad_x
        est_h = size_pt * PT_TO_MM + 2 * pad_y
        self._body.append(
            f'<rect x="{x - est_w/2:.2f}" y="{y - est_h/2:.2f}" width="{est_w:.2f}" height="{est_h:.2f}" '
            f'rx="0.5" fill="{bg}" stroke="none"/>'
        )
        self.text(x, y + size_pt * PT_TO_MM * 0.32, content, size_pt=size_pt, weight="600", color=color, anchor="middle", italic=italic)

    def elbow_callout(
        self,
        px: float,
        py: float,
        align_x: float,
        label_y: float,
        label: str,
        color: str = "#334155",
        size_pt: float = 5.6,
        dot: bool = True,
        shelf_len: float = 2.0,
    ) -> None:
        """Nature Electronics flush-aligned elbow callout: crisp hairline bent to one shared vertical margin."""
        right = align_x >= px
        bend_x = align_x - (shelf_len if right else -shelf_len)
        end_x = align_x + (0.6 if right else -0.6)
        if dot:
            self._body.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="0.52" fill="{color}"/>')
        self._body.append(
            f'<path d="M {px:.2f} {py:.2f} L {bend_x:.2f} {label_y:.2f} L {align_x:.2f} {label_y:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="0.24"/>'
        )
        anc = "start" if right else "end"
        self.text(end_x, label_y + 0.75, label, size_pt=size_pt, weight="500", color="#1E293B", anchor=anc)

    def zoom_frustum(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        q1: tuple[float, float],
        q2: tuple[float, float],
        color: str = "#64748B",
        fill_tint: str = "#94A3B8",
        fill_opacity: float = 0.06,
    ) -> None:
        """Dashed multi-scale projection frustum connecting a macro inset box to a zoomed subpanel."""
        pts = f"{p1[0]:.2f},{p1[1]:.2f} {p2[0]:.2f},{p2[1]:.2f} {q2[0]:.2f},{q2[1]:.2f} {q1[0]:.2f},{q1[1]:.2f}"
        if fill_opacity > 0:
            self._body.append(f'<polygon points="{pts}" fill="{fill_tint}" fill-opacity="{fill_opacity:.3f}" stroke="none"/>')
        self._body.append(
            f'<line x1="{p1[0]:.2f}" y1="{p1[1]:.2f}" x2="{q1[0]:.2f}" y2="{q1[1]:.2f}" stroke="{color}" stroke-width="0.26" stroke-dasharray="1.3,0.9"/>'
            f'<line x1="{p2[0]:.2f}" y1="{p2[1]:.2f}" x2="{q2[0]:.2f}" y2="{q2[1]:.2f}" stroke="{color}" stroke-width="0.26" stroke-dasharray="1.3,0.9"/>'
        )

    def bus_slash(self, x: float, y: float, bits_label: str, color: str = "#334155") -> None:
        """IEEE/VLSI diagonal bit-width bus slash (e.g., '/ 16 b') centered cleanly above wire."""
        self._body.append(
            f'<line x1="{x-0.85:.2f}" y1="{y+1.05:.2f}" x2="{x+0.85:.2f}" y2="{y-1.05:.2f}" stroke="{color}" stroke-width="0.28"/>'
        )
        self.text(x, y - 2.0, bits_label, size_pt=5.0, weight="500", color=color, anchor="middle")

    def scale_bar(
        self,
        x: float,
        y: float,
        length_mm: float,
        label: str,
        color: str = "#FFFFFF",
        thickness_mm: float = 0.65,
    ) -> None:
        """Crisp calibrated scale bar for micrographs and spatial schematics."""
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{length_mm:.2f}" height="{thickness_mm:.2f}" fill="{color}" stroke="none"/>'
        )
        self.text(x + length_mm / 2, y - 0.9, label, size_pt=5.2, weight="600", color=color, anchor="middle")

    def optical_element(
        self,
        kind: str,
        cx: float,
        cy: float,
        size: float = 5.5,
        angle: float = 0.0,
        label: str = "",
    ) -> None:
        """Standard Nature Photonics / Science orthographic optical bench glyphs: lens, mirror, beamsplitter, laser, pd."""
        r = size / 2.0
        tf = f' transform="rotate({angle:.1f} {cx:.2f} {cy:.2f})"' if abs(angle) > 1e-3 else ""
        if kind == "lens":
            self._body.append(
                f'<path d="M {cx:.2f} {cy-r:.2f} Q {cx+r*0.55:.2f} {cy:.2f} {cx:.2f} {cy+r:.2f} '
                f'Q {cx-r*0.55:.2f} {cy:.2f} {cx:.2f} {cy-r:.2f} Z" '
                f'fill="#DCEEF8" fill-opacity="0.75" stroke="#2B5B84" stroke-width="0.28"{tf}/>'
            )
        elif kind == "beamsplitter":
            self._body.append(
                f'<g{tf}>'
                f'<rect x="{cx-r*0.75:.2f}" y="{cy-r*0.75:.2f}" width="{size*0.75:.2f}" height="{size*0.75:.2f}" '
                f'fill="#E4F1FA" fill-opacity="0.7" stroke="#2B5B84" stroke-width="0.26"/>'
                f'<line x1="{cx-r*0.75:.2f}" y1="{cy-r*0.75:.2f}" x2="{cx+r*0.75:.2f}" y2="{cy+r*0.75:.2f}" stroke="#2B5B84" stroke-width="0.30"/>'
                f"</g>"
            )
        elif kind == "mirror":
            self._body.append(
                f'<g{tf}>'
                f'<line x1="{cx-r:.2f}" y1="{cy:.2f}" x2="{cx+r:.2f}" y2="{cy:.2f}" stroke="#1E293B" stroke-width="0.55"/>'
                f'<line x1="{cx-r:.2f}" y1="{cy+0.6:.2f}" x2="{cx+r:.2f}" y2="{cy+0.6:.2f}" stroke="#94A3B8" stroke-width="0.25" stroke-dasharray="0.6,0.6"/>'
                f"</g>"
            )
        elif kind == "pd":
            # Photodiode D-shaped detector symbol
            self._body.append(
                f'<path d="M {cx-r*0.5:.2f} {cy-r*0.8:.2f} H {cx:.2f} A {r*0.8:.2f} {r*0.8:.2f} 0 0 1 {cx:.2f} {cy+r*0.8:.2f} H {cx-r*0.5:.2f} Z" '
                f'fill="#E2E8F0" stroke="#334155" stroke-width="0.28"{tf}/>'
            )
        if label:
            self.text(cx, cy + r + 2.3, label, size_pt=5.2, weight="500", color="#334155", anchor="middle")

    # ---- High-Craftsmanship Physical Hardware, Photonics & Neuromorphic Primitives ----
    def feathered_beam(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        w1: float = 1.6,
        w2: float = 1.6,
        color: str = "#C84B31",
        opacity: float = 0.28,
        central_ray: bool = True,
        arrow_mid: bool = True,
    ) -> None:
        """Gaussian-waist optical/laser beam cone with soft translucent envelope and optional central ray."""
        dx, dy = x2 - x1, y2 - y1
        L = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        p1 = (x1 + nx * w1 / 2, y1 + ny * w1 / 2)
        p2 = (x2 + nx * w2 / 2, y2 + ny * w2 / 2)
        p3 = (x2 - nx * w2 / 2, y2 - ny * w2 / 2)
        p4 = (x1 - nx * w1 / 2, y1 - ny * w1 / 2)
        pts = " ".join(f"{px:.2f},{py:.2f}" for px, py in (p1, p2, p3, p4))
        self._body.append(f'<polygon points="{pts}" fill="{color}" fill-opacity="{opacity:.2f}" stroke="none"/>')
        if central_ray:
            self._body.append(
                f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                f'stroke="{color}" stroke-width="0.34" stroke-opacity="0.88"/>'
            )
            if arrow_mid:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                ax, ay = mx + dx / L * 1.1, my + dy / L * 1.1
                mid = self._ensure_arrow(color)
                self._body.append(
                    f'<line x1="{mx:.2f}" y1="{my:.2f}" x2="{ax:.2f}" y2="{ay:.2f}" '
                    f'stroke="{color}" stroke-width="0.34" marker-end="url(#{mid})"/>'
                )

    def nonlinear_crystal_3d(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        d: float = 3.2,
        label: str = "",
        sublabel: str = "",
        chirped: bool = False,
        tone: str = "blue",
    ) -> None:
        """Orthographic 3D transparent nonlinear crystal (DOPA / chirped PPLN AFC) with optional poling stripes."""
        t = TONES.get(tone, TONES["blue"])
        dx, dy = d * 0.82, -d * 0.55
        # Top face
        top_pts = f"{x:.2f},{y:.2f} {x+dx:.2f},{y+dy:.2f} {x+w+dx:.2f},{y+dy:.2f} {x+w:.2f},{y:.2f}"
        # Right side face
        right_pts = f"{x+w:.2f},{y:.2f} {x+w+dx:.2f},{y+dy:.2f} {x+w+dx:.2f},{y+h+dy:.2f} {x+w:.2f},{y+h:.2f}"
        self._body.append(
            f'<polygon points="{top_pts}" fill="{t["band"]}" fill-opacity="0.72" stroke="{t["stroke"]}" stroke-width="0.26" stroke-linejoin="round"/>'
            f'<polygon points="{right_pts}" fill="{t["stroke"]}" fill-opacity="0.22" stroke="{t["stroke"]}" stroke-width="0.26" stroke-linejoin="round"/>'
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{t["fill"]}" fill-opacity="0.76" stroke="{t["stroke"]}" stroke-width="0.30"/>'
        )
        # Quasi-phase-matching poling stripes (uniform for DOPA, chirped spacing for AFC!)
        n_stripes = 11 if chirped else 8
        for i in range(1, n_stripes):
            u = (i / n_stripes) ** (1.42 if chirped else 1.0)
            sx = x + u * w
            self._body.append(
                f'<line x1="{sx:.2f}" y1="{y+0.3:.2f}" x2="{sx:.2f}" y2="{y+h-0.3:.2f}" '
                f'stroke="{t["stroke"]}" stroke-width="0.18" stroke-opacity="0.42"/>'
                f'<line x1="{sx:.2f}" y1="{y:.2f}" x2="{sx+dx:.2f}" y2="{y+dy:.2f}" '
                f'stroke="{t["stroke"]}" stroke-width="0.16" stroke-opacity="0.32"/>'
            )
        if label:
            self.text(x + w / 2, y + h + 3.0, label, size_pt=5.8, weight="600", color=t["title"], anchor="middle")
        if sublabel:
            self.text(x + w / 2, y + h + 5.6, sublabel, size_pt=5.0, color="#475569", anchor="middle")

    def diffraction_grating(
        self,
        cx: float,
        cy: float,
        h: float = 12.0,
        angle_deg: float = -18.0,
        label: str = "DG",
    ) -> None:
        """Ruled reflective diffraction grating glyph with crisp micro-grooves."""
        n_teeth = 10
        y0 = cy - h / 2
        step = h / n_teeth
        pts = [f"{cx-1.3:.2f},{y0:.2f}", f"{cx+0.4:.2f},{y0:.2f}"]
        for i in range(n_teeth):
            yt = y0 + i * step
            pts.append(f"{cx+1.25:.2f},{yt + step*0.5:.2f}")
            pts.append(f"{cx+0.4:.2f},{yt + step:.2f}")
        pts.append(f"{cx-1.3:.2f},{y0+h:.2f}")
        self._body.append(
            f'<polygon points="{" ".join(pts)}" fill="#CBD5E1" stroke="#334155" stroke-width="0.28" '
            f'stroke-linejoin="round" transform="rotate({angle_deg:.1f} {cx:.2f} {cy:.2f})"/>'
        )
        if label:
            self.text(cx, cy + h / 2 + 3.2, label, size_pt=5.5, weight="600", color="#1E293B", anchor="middle")

    def camera_sensor_array(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        cols: int = 8,
        rows: int = 3,
        intensities: Sequence[float] = (),
        color: str = "#2B5B84",
        label: str = "EMCCD",
    ) -> None:
        """Discrete pixel sensor array (EMCCD / CMOS spectrometer) showing frequency-bin quantization."""
        self._body.append(
            f'<rect x="{x-1.2:.2f}" y="{y-1.2:.2f}" width="{w+2.4:.2f}" height="{h+2.4:.2f}" rx="0.9" '
            f'fill="#E2E8F0" stroke="#334155" stroke-width="0.30"/>'
        )
        cw, ch = w / cols, h / rows
        for r in range(rows):
            for c_i in range(cols):
                idx = c_i if len(intensities) == cols else (r * cols + c_i)
                val = float(intensities[idx]) if idx < len(intensities) else 0.15
                op = max(0.06, min(0.92, val))
                px, py = x + c_i * cw, y + r * ch
                self._body.append(
                    f'<rect x="{px+0.15:.2f}" y="{py+0.15:.2f}" width="{cw-0.3:.2f}" height="{ch-0.3:.2f}" '
                    f'fill="{color}" fill-opacity="{op:.2f}" stroke="#475569" stroke-width="0.16"/>'
                )
        if label:
            self.text(x + w / 2, y + h + 3.8, label, size_pt=5.6, weight="600", color="#0F172A", anchor="middle")

    def memristor_crossbar_2d(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        rows: int = 4,
        cols: int = 5,
        accent: str = "#C84B31",
        weights: Sequence[float] = (),
        label: str = "",
        sublabel: str = "",
        bg_fill: str = "#FFFFFF",
    ) -> None:
        """Crisp semiconductor / memristor crossbar array with exact wordlines, bitlines, and conductance nodes."""
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="0.9" '
            f'fill="{bg_fill}" stroke="#475569" stroke-width="0.28"/>'
        )
        pad_x, pad_y = 2.6, 2.4
        xs = [x + pad_x + i * (w - 2 * pad_x) / max(1, cols - 1) for i in range(cols)]
        ys = [y + pad_y + j * (h - 2 * pad_y) / max(1, rows - 1) for j in range(rows)]
        for py in ys:
            self._body.append(f'<line x1="{x+1.0:.2f}" y1="{py:.2f}" x2="{x+w-1.0:.2f}" y2="{py:.2f}" stroke="#64748B" stroke-width="0.26"/>')
        for px in xs:
            self._body.append(f'<line x1="{px:.2f}" y1="{y+1.0:.2f}" x2="{px:.2f}" y2="{y+h-1.0:.2f}" stroke="#94A3B8" stroke-width="0.26"/>')
        k = 0
        for r in range(rows):
            for c_i in range(cols):
                wt = float(weights[k % len(weights)]) if weights else (0.35 + 0.55 * ((r * 3 + c_i * 5) % 7) / 6.0)
                k += 1
                cx, cy = xs[c_i], ys[r]
                # Crosspoint memristor tilted resistor / node glyph
                self._body.append(
                    f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="1.05" fill="#FFFFFF" stroke="#334155" stroke-width="0.22"/>'
                    f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{0.42 + 0.50*wt:.2f}" fill="{accent}" fill-opacity="{0.28 + 0.65*wt:.2f}"/>'
                )
        if label:
            self.text(x + w / 2, y + h + 3.0, label, size_pt=5.6, weight="600", color="#0F172A", anchor="middle")
        if sublabel:
            self.text(x + w / 2, y + h + 5.4, sublabel, size_pt=4.9, color="#475569", anchor="middle")

    def digital_bitstream(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        bits: str = "10110010",
        color: str = "#334155",
        label: str = "",
    ) -> None:
        """Crisp digital square-wave logic trace with binary labels above transitions."""
        n = len(bits)
        bw = w / max(1, n)
        hi_y, lo_y = y + 1.4, y + h - 0.8
        pts: list[tuple[float, float]] = []
        for i, b in enumerate(bits):
            by = hi_y if b == "1" else lo_y
            x0, x1 = x + i * bw, x + (i + 1) * bw
            pts.append((x0, by))
            pts.append((x1, by))
            self.text((x0 + x1) / 2, y + 0.6, b, size_pt=4.6, weight="500", color=color, anchor="middle")
        d = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts)
        self._body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="0.34" stroke-linejoin="miter"/>')
        if label:
            self.text(x + w / 2, y + h + 2.4, label, size_pt=5.0, color="#475569", anchor="middle")

    def adc_converter(
        self,
        x: float,
        y: float,
        w: float = 11.5,
        h: float = 9.0,
        label: str = "ADC",
        tone: str = "amber",
    ) -> None:
        """Standardized chamfered ADC/DAC converter block with clean visual emphasis."""
        t = TONES.get(tone, TONES["amber"])
        ch = min(2.4, w * 0.24)
        pts = (
            f"{x:.2f},{y+h/2:.2f} {x+ch:.2f},{y:.2f} {x+w:.2f},{y:.2f} "
            f"{x+w:.2f},{y+h:.2f} {x+ch:.2f},{y+h:.2f}"
        )
        self._body.append(
            f'<polygon points="{pts}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.32" stroke-linejoin="round"/>'
        )
        self.text(x + (w + ch) / 2, y + h / 2 + 0.85, label, size_pt=5.8, weight="600", color=t["title"], anchor="middle")

    def curved_ribbon_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        width_mm: float = 3.2,
        color: str = "#C84B31",
        opacity: float = 0.22,
    ) -> None:
        """Nature NeuRRAM-style flat borderless muted narrative ribbon connecting macro modules."""
        cx1 = x1 + (x2 - x1) * 0.48
        cx2 = x1 + (x2 - x1) * 0.52
        self._body.append(
            f'<path d="M {x1:.2f} {y1:.2f} C {cx1:.2f} {y1:.2f} {cx2:.2f} {y2:.2f} {x2:.2f} {y2:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{width_mm:.2f}" stroke-opacity="{opacity:.2f}" stroke-linecap="butt"/>'
        )

    def reservoir_graph(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        tone: str = "blue",
        is_analog: bool = True,
        label: str = "",
        sublabel: str = "",
    ) -> None:
        """Clean recurrent reservoir hardware topology (analog dynamic memristor nodes vs digital logic cells)."""
        t = TONES.get(tone, TONES["blue"])
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="1.2" '
            f'fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.30"/>'
        )
        # Fixed aesthetically balanced 7-node recurrent layout inside box
        rel_nodes = [
            (0.20, 0.28), (0.50, 0.19), (0.80, 0.28),
            (0.35, 0.53), (0.66, 0.53),
            (0.22, 0.78), (0.76, 0.78),
        ]
        edges = [(0, 1), (1, 2), (0, 3), (3, 1), (3, 4), (4, 2), (5, 3), (3, 5), (4, 6), (6, 4), (1, 4), (5, 6)]
        pts = [(x + rx * w, y + ry * h) for rx, ry in rel_nodes]
        for a, b in edges:
            self._body.append(
                f'<line x1="{pts[a][0]:.2f}" y1="{pts[a][1]:.2f}" x2="{pts[b][0]:.2f}" y2="{pts[b][1]:.2f}" '
                f'stroke="{t["stroke"]}" stroke-width="0.22" stroke-opacity="0.55"/>'
            )
        for px, py in pts:
            if is_analog:
                self._body.append(
                    f'<circle cx="{px:.2f}" cy="{py:.2f}" r="1.45" fill="#FFFFFF" stroke="{t["stroke"]}" stroke-width="0.30"/>'
                    f'<circle cx="{px:.2f}" cy="{py:.2f}" r="0.62" fill="{t["stroke"]}"/>'
                )
            else:
                self._body.append(
                    f'<rect x="{px-1.45:.2f}" y="{py-1.2:.2f}" width="2.9" height="2.4" rx="0.3" '
                    f'fill="#FFFFFF" stroke="{t["stroke"]}" stroke-width="0.28"/>'
                    f'<text x="{px:.2f}" y="{py+0.65:.2f}" text-anchor="middle" font-family="{self.font}" '
                    f'font-size="1.45" fill="{t["title"]}">0/1</text>'
                )
        if label:
            self.text(x + w / 2, y + h + 3.0, label, size_pt=5.6, weight="600", color="#0F172A", anchor="middle")
        if sublabel:
            self.text(x + w / 2, y + h + 5.4, sublabel, size_pt=4.9, color="#475569", anchor="middle")

    # ---- Compact Device & Architecture Micro-Glyphs ("Show, Don't Bullet-List") ----
    def device_micro_glyph(self, kind: str, cx: float, cy: float, size: float = 6.5, label: str = "") -> None:
        """Authentic IEEE/Nature semiconductor device symbols: mosfet, fefet, rram_1t1r, nvcap."""
        r = size / 2.0
        st = "#1E293B"
        if kind in ("mosfet", "fefet"):
            # Gate bar + ferroelectric layer (for fefet) + channel + S/D leads
            self._body.append(
                f'<line x1="{cx-r*0.75:.2f}" y1="{cy-r*0.55:.2f}" x2="{cx+r*0.75:.2f}" y2="{cy-r*0.55:.2f}" stroke="{st}" stroke-width="0.34"/>'
                f'<line x1="{cx:.2f}" y1="{cy-r:.2f}" x2="{cx:.2f}" y2="{cy-r*0.55:.2f}" stroke="{st}" stroke-width="0.28"/>'
                f'<line x1="{cx-r*0.75:.2f}" y1="{cy+r*0.10:.2f}" x2="{cx+r*0.75:.2f}" y2="{cy+r*0.10:.2f}" stroke="{st}" stroke-width="0.34"/>'
                f'<path d="M {cx-r:.2f} {cy+r*0.75:.2f} H {cx-r*0.55:.2f} V {cy+r*0.10:.2f} M {cx+r:.2f} {cy+r*0.75:.2f} H {cx+r*0.55:.2f} V {cy+r*0.10:.2f}" fill="none" stroke="{st}" stroke-width="0.28"/>'
            )
            if kind == "fefet":
                self._body.append(
                    f'<rect x="{cx-r*0.65:.2f}" y="{cy-r*0.42:.2f}" width="{r*1.30:.2f}" height="{r*0.40:.2f}" fill="#D6E6F2" stroke="#2B5B84" stroke-width="0.22"/>'
                )
        elif kind == "rram_1t1r":
            # Memristor zigzag + box symbol
            self._body.append(
                f'<line x1="{cx-r:.2f}" y1="{cy:.2f}" x2="{cx-r*0.55:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="0.28"/>'
                f'<rect x="{cx-r*0.55:.2f}" y="{cy-r*0.42:.2f}" width="{r*1.10:.2f}" height="{r*0.84:.2f}" fill="#FDF3EF" stroke="#C24E2D" stroke-width="0.28"/>'
                f'<path d="M {cx-r*0.42:.2f} {cy:.2f} l {r*0.16:.2f} -0.9 l {r*0.20:.2f} 1.8 l {r*0.20:.2f} -1.8 l {r*0.16:.2f} 0.9" fill="none" stroke="#C24E2D" stroke-width="0.26"/>'
                f'<line x1="{cx+r*0.55:.2f}" y1="{cy:.2f}" x2="{cx+r:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="0.28"/>'
            )
        elif kind == "nvcap":
            # Non-volatile capacitor symbol (two plates + dielectric fill)
            self._body.append(
                f'<line x1="{cx-r:.2f}" y1="{cy:.2f}" x2="{cx-r*0.24:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="0.28"/>'
                f'<line x1="{cx-r*0.24:.2f}" y1="{cy-r*0.65:.2f}" x2="{cx-r*0.24:.2f}" y2="{cy+r*0.65:.2f}" stroke="{st}" stroke-width="0.38"/>'
                f'<rect x="{cx-r*0.14:.2f}" y="{cy-r*0.55:.2f}" width="{r*0.28:.2f}" height="{r*1.10:.2f}" fill="#CFEAE8" stroke="none"/>'
                f'<line x1="{cx+r*0.24:.2f}" y1="{cy-r*0.65:.2f}" x2="{cx+r*0.24:.2f}" y2="{cy+r*0.65:.2f}" stroke="{st}" stroke-width="0.38"/>'
                f'<line x1="{cx+r*0.24:.2f}" y1="{cy:.2f}" x2="{cx+r:.2f}" y2="{cy:.2f}" stroke="{st}" stroke-width="0.28"/>'
            )
        if label:
            self.text(cx, cy + r + 2.2, label, size_pt=4.8, weight="600", color="#334155", anchor="middle")

    def mlp_mini_glyph(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        layers: Sequence[int] = (4, 3),
        color: str = "#335C81",
    ) -> None:
        """Crisp minimalist fully-connected neural readout icon (Nature Electronics idiom)."""
        n_l = len(layers)
        xs = [x + w * (i + 0.5) / n_l for i in range(n_l)]
        layer_pts: list[list[tuple[float, float]]] = []
        for lx, cnt in zip(xs, layers):
            ys = [y + h * (j + 0.5) / cnt for j in range(cnt)]
            layer_pts.append([(lx, py) for py in ys])
        for i in range(n_l - 1):
            for p1 in layer_pts[i]:
                for p2 in layer_pts[i + 1]:
                    self._body.append(
                        f'<line x1="{p1[0]:.2f}" y1="{p1[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}" '
                        f'stroke="#64748B" stroke-width="0.22" stroke-opacity="0.7"/>'
                    )
        for pts in layer_pts:
            for px, py in pts:
                self._body.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="1.25" fill="{color}" stroke="#FFFFFF" stroke-width="0.25"/>')

    def dimension_bar(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        label: str,
        color: str = "#334155",
        tick_mm: float = 1.4,
        label_dy: float = -1.3,
    ) -> None:
        mid = self._ensure_arrow(color)
        dx, dy = x2 - x1, y2 - y1
        L = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / L * tick_mm, dx / L * tick_mm
        self._body.append(
            f'<line x1="{x1-nx:.2f}" y1="{y1-ny:.2f}" x2="{x1+nx:.2f}" y2="{y1+ny:.2f}" stroke="{color}" stroke-width="0.24"/>'
            f'<line x1="{x2-nx:.2f}" y1="{y2-ny:.2f}" x2="{x2+nx:.2f}" y2="{y2+ny:.2f}" stroke="{color}" stroke-width="0.24"/>'
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="0.26" '
            f'marker-start="url(#{mid})" marker-end="url(#{mid})"/>'
        )
        self.text((x1 + x2) / 2, (y1 + y2) / 2 + label_dy, label, size_pt=5.4, weight="500", color=color, anchor="middle")

    # ---- Engineering / Chip / Instrumentation Domain Primitives ----
    def isometric_slab(
        self,
        cx: float,
        cy: float,
        wx: float,
        wy: float,
        thickness: float,
        top_fill: str = "#E2E8F0",
        left_fill: str = "#CBD5E1",
        right_fill: str = "#94A3B8",
        stroke: str = "#334155",
        stroke_mm: float = 0.28,
    ) -> None:
        """Crisp orthographic 2.5D wafer/die/thin-film slab (flat CAD shading, zero glossy AI gradients)."""
        c30, s30 = 0.866, 0.500
        # Top diamond vertices: back, right, front, left
        p_back = (cx, cy - (wx + wy) * s30 * 0.5)
        p_right = (cx + wx * c30 * 0.5, cy + (wx - wy) * s30 * 0.5)
        p_front = (cx + (wx - wy) * c30 * 0.5, cy + (wx + wy) * s30 * 0.5)
        p_left = (cx - wy * c30 * 0.5, cy + (wy - wx) * s30 * 0.5)
        # Re-center symmetrically
        p_top = (cx, cy - (wx + wy) * 0.25)
        p_r = (cx + wx * 0.5 * c30, cy - (wy - wx) * 0.25)
        p_b = (cx + (wx - wy) * 0.5 * c30, cy + (wx + wy) * 0.25)
        p_l = (cx - wy * 0.5 * c30, cy - (wx - wy) * 0.25)
        t = thickness
        p_l2 = (p_l[0], p_l[1] + t)
        p_b2 = (p_b[0], p_b[1] + t)
        p_r2 = (p_r[0], p_r[1] + t)

        def poly(pts: Sequence[tuple[float, float]], fill: str) -> str:
            s = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
            return f'<polygon points="{s}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_mm:.2f}" stroke-linejoin="round"/>'

        self._body.append(poly([p_l, p_b, p_b2, p_l2], left_fill))
        self._body.append(poly([p_b, p_r, p_r2, p_b2], right_fill))
        self._body.append(poly([p_top, p_r, p_b, p_l], top_fill))

    def die_package(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        pins_per_side: int = 6,
        title: str = "ASIC Die",
        subblocks: Sequence[tuple[float, float, float, float, str, str]] = (),
    ) -> None:
        """Clean QFN/chip package floorplan with perimeter I/O pads and internal sub-blocks."""
        pin_len = 1.6
        pin_w = 0.85
        # Perimeter pins
        for i in range(pins_per_side):
            fx = x + w * (i + 0.8) / (pins_per_side + 0.6)
            self._body.append(
                f'<rect x="{fx-pin_w/2:.2f}" y="{y-pin_len:.2f}" width="{pin_w:.2f}" height="{pin_len:.2f}" fill="#C49A3A" stroke="#734C0D" stroke-width="0.18"/>'
                f'<rect x="{fx-pin_w/2:.2f}" y="{y+h:.2f}" width="{pin_w:.2f}" height="{pin_len:.2f}" fill="#C49A3A" stroke="#734C0D" stroke-width="0.18"/>'
            )
            fy = y + h * (i + 0.8) / (pins_per_side + 0.6)
            self._body.append(
                f'<rect x="{x-pin_len:.2f}" y="{fy-pin_w/2:.2f}" width="{pin_len:.2f}" height="{pin_w:.2f}" fill="#C49A3A" stroke="#734C0D" stroke-width="0.18"/>'
                f'<rect x="{x+w:.2f}" y="{fy-pin_w/2:.2f}" width="{pin_len:.2f}" height="{pin_w:.2f}" fill="#C49A3A" stroke="#734C0D" stroke-width="0.18"/>'
            )
        # Package substrate + inner silicon die frame
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="1.0" fill="#E2E8F0" stroke="#334155" stroke-width="0.35"/>'
            f'<rect x="{x+1.8:.2f}" y="{y+1.8:.2f}" width="{w-3.6:.2f}" height="{h-3.6:.2f}" rx="0.6" fill="#FFFFFF" stroke="#64748B" stroke-width="0.24"/>'
        )
        # Pin-1 index dot
        self._body.append(f'<circle cx="{x+3.1:.2f}" cy="{y+3.1:.2f}" r="0.55" fill="#475569"/>')
        if title:
            self.text(x + w / 2, y + 4.3, title, size_pt=5.8, weight="600", color="#0F172A", anchor="middle")
        # Subblocks given in normalized coordinates (rx, ry, rw, rh, label, tone) inside inner frame
        ix, iy, iw, ih = x + 2.4, y + 5.4, w - 4.8, h - 7.8
        for rx, ry, rw, rh, lbl, tn in subblocks:
            self.module_box(
                ix + rx * iw, iy + ry * ih, rw * iw, rh * ih,
                lbl, tone=tn, rx=0.6, title_pt=5.2, stroke_mm=0.22,
            )

    def circuit_block(
        self,
        kind: str,
        cx: float,
        cy: float,
        size: float = 7.0,
        label: str = "",
        tone: str = "blue",
    ) -> None:
        """Publication-grade IEEE/Nature Electronics circuit primitives: opamp, lna, adc, mixer, filter."""
        t = TONES.get(tone, TONES["blue"])
        r = size / 2.0
        if kind in ("opamp", "lna", "amp"):
            pts = f"{cx-r:.2f},{cy-r*0.85:.2f} {cx+r:.2f},{cy:.2f} {cx-r:.2f},{cy+r*0.85:.2f}"
            self._body.append(
                f'<polygon points="{pts}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.32" stroke-linejoin="round"/>'
            )
            if label:
                self.text(cx - r * 0.22, cy + 0.7, label, size_pt=5.2, weight="600", color=t["title"], anchor="middle")
        elif kind == "mixer":
            self._body.append(
                f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.32"/>'
                f'<line x1="{cx-r*0.65:.2f}" y1="{cy-r*0.65:.2f}" x2="{cx+r*0.65:.2f}" y2="{cy+r*0.65:.2f}" stroke="{t["stroke"]}" stroke-width="0.28"/>'
                f'<line x1="{cx+r*0.65:.2f}" y1="{cy-r*0.65:.2f}" x2="{cx-r*0.65:.2f}" y2="{cy+r*0.65:.2f}" stroke="{t["stroke"]}" stroke-width="0.28"/>'
            )
            if label:
                self.text(cx, cy + r + 2.4, label, size_pt=5.2, weight="500", color="#334155", anchor="middle")
        elif kind == "filter":
            self._body.append(
                f'<rect x="{cx-r:.2f}" y="{cy-r*0.75:.2f}" width="{size:.2f}" height="{size*0.75:.2f}" rx="0.8" '
                f'fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.32"/>'
            )
            # Subtle low-pass / sine glyphs
            for dy in (-1.1, 0.0, 1.1):
                self._body.append(
                    f'<path d="M {cx-r*0.55:.2f} {cy+dy:.2f} q {r*0.28:.2f} -0.7 {r*0.55:.2f} 0 t {r*0.55:.2f} 0" '
                    f'fill="none" stroke="{t["stroke"]}" stroke-width="0.22"/>'
                )
            if label:
                self.text(cx, cy + r * 0.75 + 2.4, label, size_pt=5.2, weight="500", color="#334155", anchor="middle")
        elif kind == "adc":
            pts = (
                f"{cx-r*1.1:.2f},{cy:.2f} {cx-r*0.45:.2f},{cy-r*0.75:.2f} "
                f"{cx+r*1.1:.2f},{cy-r*0.75:.2f} {cx+r*1.1:.2f},{cy+r*0.75:.2f} "
                f"{cx-r*0.45:.2f},{cy+r*0.75:.2f}"
            )
            self._body.append(
                f'<polygon points="{pts}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.32" stroke-linejoin="round"/>'
            )
            self.text(cx + r * 0.25, cy + 0.7, label or "ADC", size_pt=5.3, weight="600", color=t["title"], anchor="middle")

    def mini_waveform(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        xs: Sequence[float],
        ys: Sequence[float],
        color: str = "#2B5B84",
        fill_under: bool = True,
        axis_label: str = "",
        y2: Sequence[float] | None = None,
        color2: str = "#C24E2D",
    ) -> None:
        """Crisp inline signal trace / waveform / cross-section profile inside a Fig. 1 diagram."""
        # Clean L-axis only (top & right spines off)
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#FFFFFF" stroke="none"/>'
            f'<path d="M {x:.2f} {y:.2f} V {y+h:.2f} H {x+w:.2f}" fill="none" stroke="#475569" stroke-width="0.24"/>'
        )
        xmin, xmax = min(xs), max(xs)
        all_y = list(ys) + (list(y2) if y2 is not None else [])
        ymin, ymax = min(all_y), max(all_y)
        yr = max(1e-9, ymax - ymin)
        xr = max(1e-9, xmax - xmin)

        def map_pts(vals: Sequence[float]) -> list[tuple[float, float]]:
            return [
                (x + 0.8 + (xv - xmin) / xr * (w - 1.6), y + h - 0.9 - (yv - ymin) / yr * (h - 1.8))
                for xv, yv in zip(xs, vals)
            ]

        pts1 = map_pts(ys)
        d1 = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts1)
        if fill_under:
            d_fill = f"{d1} L {pts1[-1][0]:.2f} {y+h-0.2:.2f} L {pts1[0][0]:.2f} {y+h-0.2:.2f} Z"
            self._body.append(f'<path d="{d_fill}" fill="{color}" fill-opacity="0.11" stroke="none"/>')
        self._body.append(f'<path d="{d1}" fill="none" stroke="{color}" stroke-width="0.38" stroke-linecap="round"/>')

        if y2 is not None:
            pts2 = map_pts(y2)
            d2 = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts2)
            self._body.append(f'<path d="{d2}" fill="none" stroke="{color2}" stroke-width="0.36" stroke-dasharray="1.2,0.8"/>')

        if axis_label:
            self.text(x + w / 2, y + h + 2.5, axis_label, size_pt=5.2, color="#475569", anchor="middle")

    def embed_png(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        png_path: str | Path,
        border_color: str = "",
        preserve_aspect: str = "xMidYMid meet",
    ) -> None:
        """Embed a high-DPI Matplotlib plot or SEM/AFM micrograph losslessly inside the SVG."""
        b64 = base64.b64encode(Path(png_path).read_bytes()).decode("ascii")
        self._body.append(
            f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'preserveAspectRatio="{preserve_aspect}" href="data:image/png;base64,{b64}"/>'
        )
        if border_color:
            self._body.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="none" '
                f'stroke="{border_color}" stroke-width="0.24"/>'
            )

    def isometric_slab_stack(
        self,
        cx: float,
        cy: float,
        w: float = 9.0,
        h: float = 12.0,
        tilt_dx: float = 4.2,
        tilt_dy: float = -3.0,
        tone: str = "teal",
        label: str = "",
        dashed: bool = False,
        opacity: float = 0.72,
    ) -> tuple[float, float]:
        """Draw a 3D isometric translucent optical/tensor slab (Nature Photonics D²NN / D-NIN / 3D CNN style).

        Use this instead of flat 2D rounded boxes in sub-panels (c–e) so 3D physical consistency
        is maintained across the entire Fig. 1. Returns (cx, cy) for chaining curved or diagonal connectors.
        """
        t = TONES.get(tone, TONES["teal"])
        x0, y0 = cx - w * 0.5, cy - h * 0.5
        p0 = (x0, y0 + h)
        p1 = (x0, y0)
        p2 = (x0 + tilt_dx, y0 + tilt_dy)
        p3 = (x0 + tilt_dx, y0 + h + tilt_dy)
        pts = " ".join(f"{px:.2f},{py:.2f}" for px, py in (p0, p1, p2, p3))
        dash_attr = ' stroke-dasharray="1.1,0.8"' if dashed else ""
        fill_col = "#F1F5F9" if dashed else t["fill"]
        stroke_col = "#64748B" if dashed else t["stroke"]
        self._body.append(
            f'<polygon points="{pts}" fill="{fill_col}" fill-opacity="{opacity:.2f}" '
            f'stroke="{stroke_col}" stroke-width="0.30"{dash_attr} stroke-linejoin="round"/>'
        )
        if not dashed:
            # Subtle isometric thickness bevel on right edge
            th = 0.85
            b_pts = (
                f"{p2[0]:.2f},{p2[1]:.2f} {p2[0]+th:.2f},{p2[1]:.2f} "
                f"{p3[0]+th:.2f},{p3[1]:.2f} {p3[0]:.2f},{p3[1]:.2f}"
            )
            self._body.append(
                f'<polygon points="{b_pts}" fill="{stroke_col}" fill-opacity="0.35" '
                f'stroke="{stroke_col}" stroke-width="0.22" stroke-linejoin="round"/>'
            )
        if label:
            lx = x0 + tilt_dx * 0.52
            ly = y0 + h * 0.54 + tilt_dy * 0.48
            self.text(lx, ly, label, size_pt=4.8, weight="700", color=t["title"], anchor="middle")
        return (x0 + tilt_dx * 0.5, y0 + h * 0.5 + tilt_dy * 0.5)

    def imaging_beam_to_ccd(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        beam_radius: float = 3.2,
        beam_color: str = "#C24E2D",
        ccd_color: str = "#24527A",
        spots: Sequence[tuple[float, str]] = ((-1.2, "#C24E2D"), (1.2, "#24527A")),
        label: str = "CCD",
    ) -> None:
        """Draw a 3D translucent cylindrical optical imaging beam projecting separated states onto a tilted CCD plate."""
        gid = f"imbeam_{abs(hash((round(x0, 1), round(y0, 1), beam_color))) % 99999}"
        self.add_def(
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{beam_color}" stop-opacity="0.32"/>'
            f'<stop offset="50%" stop-color="{beam_color}" stop-opacity="0.10"/>'
            f'<stop offset="100%" stop-color="{beam_color}" stop-opacity="0.32"/>'
            f"</linearGradient>"
        )
        # Cylindrical translucent beam envelope
        self._body.append(
            f'<polygon points="{x0:.2f},{y0-beam_radius:.2f} {x1:.2f},{y1-beam_radius:.2f} '
            f'{x1:.2f},{y1+beam_radius:.2f} {x0:.2f},{y0+beam_radius:.2f}" '
            f'fill="url(#{gid})" stroke="{beam_color}" stroke-opacity="0.35" stroke-width="0.22"/>'
            f'<ellipse cx="{x0:.2f}" cy="{y0:.2f}" rx="{beam_radius*0.38:.2f}" ry="{beam_radius:.2f}" '
            f'fill="{beam_color}" fill-opacity="0.14" stroke="{beam_color}" stroke-opacity="0.45" stroke-width="0.24"/>'
        )
        # Tilted 3D CCD detector plate at (x1, y1)
        pw, ph = 2.8, beam_radius * 2.5
        p_pts = (
            f"{x1-0.6:.2f},{y1-ph*0.46:.2f} {x1+pw:.2f},{y1-ph*0.58:.2f} "
            f"{x1+pw:.2f},{y1+ph*0.44:.2f} {x1-0.6:.2f},{y1+ph*0.56:.2f}"
        )
        self._body.append(
            f'<polygon points="{p_pts}" fill="{ccd_color}" fill-opacity="0.82" '
            f'stroke="#1E293B" stroke-width="0.30" stroke-linejoin="round"/>'
        )
        # Projected spots inside beam and on CCD face
        xm = (x0 + x1) * 0.52
        ym = (y0 + y1) * 0.52
        for dy_off, scol in spots:
            self._body.append(
                f'<circle cx="{xm:.2f}" cy="{ym+dy_off:.2f}" r="0.95" fill="{scol}" stroke="#FFFFFF" stroke-width="0.20"/>'
                f'<ellipse cx="{x1+pw*0.35:.2f}" cy="{y1+dy_off:.2f}" rx="0.55" ry="0.95" fill="{scol}" fill-opacity="0.88"/>'
            )
        if label:
            self.text(x1 + pw * 0.5, y1 + ph * 0.58 + 2.8, label, size_pt=5.2, weight="700", color="#1E293B", anchor="middle")

    # ---- Round 3 Hardware, Optics & Survey Taxonomy Primitives ----
    def coordinate_triad(
        self,
        cx: float,
        cy: float,
        size: float = 7.5,
        labels: tuple[str, str, str] = ("x", "y", "z"),
        color: str = "#1E293B",
    ) -> None:
        """3D right-handed physics/optics coordinate triad (up=labels[0], out-of-page=labels[1], right=labels[2])."""
        self.wire([(cx, cy), (cx, cy - size)], color=color, width_mm=0.38, arrow_end=True)
        self.wire([(cx, cy), (cx + size, cy)], color=color, width_mm=0.38, arrow_end=True)
        # Out-of-page dot-circle at origin
        self._body.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="1.35" fill="#FFFFFF" stroke="{color}" stroke-width="0.32"/>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="0.48" fill="{color}"/>'
        )
        self.text(cx - 1.6, cy - size + 0.6, labels[0], size_pt=5.2, weight="700", color=color, anchor="end", italic=True)
        self.text(cx - 2.0, cy + 2.4, labels[1], size_pt=5.2, weight="700", color=color, anchor="end", italic=True)
        self.text(cx + size + 1.2, cy + 1.2, labels[2], size_pt=5.2, weight="700", color=color, anchor="start", italic=True)

    def fiber_collimator(
        self,
        x: float,
        y: float,
        angle_deg: float = 0.0,
        jacket_color: str = "#24527A",
        label: str = "",
        lbl_dy: float = -4.6,
    ) -> None:
        """Realistic corrugated optical fiber pigtail + metallic threaded ferrule + collimating lens glyph."""
        g_parts = [
            # Corrugated strain-relief boot (left)
            f'<line x1="-10.5" y1="0" x2="-5.5" y2="0" stroke="{jacket_color}" stroke-width="0.85"/>',
        ]
        for bx in (-9.2, -7.8, -6.4):
            g_parts.append(f'<line x1="{bx:.1f}" y1="-1.25" x2="{bx:.1f}" y2="1.25" stroke="{jacket_color}" stroke-width="0.48"/>')
        g_parts.extend([
            # Metallic threaded barrel + collimating flange
            '<rect x="-5.5" y="-2.2" width="4.4" height="4.4" rx="0.4" fill="#94A3B8" stroke="#1E293B" stroke-width="0.30"/>',
            '<rect x="-1.1" y="-2.8" width="2.2" height="5.6" rx="0.3" fill="#CBD5E1" stroke="#1E293B" stroke-width="0.30"/>',
            # Front plano-convex collimating lens
            '<path d="M 1.1 -2.4 Q 2.6 0 1.1 2.4 Z" fill="#D6E8F5" stroke="#24527A" stroke-width="0.28"/>',
        ])
        self._body.append(
            f'<g transform="translate({x:.2f},{y:.2f}) rotate({angle_deg:.1f})">' + "".join(g_parts) + "</g>"
        )
        if label:
            self.text(x - 3.0, y + lbl_dy, label, size_pt=5.2, weight="700", color="#1E293B", anchor="middle")

    def opamp_diff(
        self,
        cx: float,
        cy: float,
        size: float = 7.6,
        angle_deg: float = 0.0,
        fill: str = "#EFF5FA",
        stroke: str = "#1E293B",
        label: str = "BPD",
        lbl_dx: float = 0.0,
        lbl_dy: float = 6.2,
    ) -> None:
        """Crisp IEEE triangular differential amplifier / balanced photodetector readout symbol.

        Draws upright '+' and '-' signs regardless of rotation angle (so 90° downward op-amps
        never render '-' as a vertical bar!). For angle_deg=90 (pointing down), '+' is on the LEFT
        input and '-' is on the RIGHT input.
        """
        hs = size * 0.5
        pts = f"{-hs:.2f},{-hs:.2f} {-hs:.2f},{hs:.2f} {hs*1.15:.2f},0.00"
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)

        def rot_pt(lx: float, ly: float) -> tuple[float, float]:
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

        # In local unrotated coords (pointing right): '+' at upper-left, '-' at lower-left.
        # When rotated +90° (pointing down), upper-left maps to right; flip local sign y when angle_deg > 45
        # so left input is '+' and right input is '-'.
        y_plus = hs * 0.42 if 45.0 <= (angle_deg % 360.0) <= 135.0 else -hs * 0.42
        y_minus = -y_plus
        px, py = rot_pt(-hs + 1.8, y_plus)
        mx, my = rot_pt(-hs + 1.8, y_minus)
        s = 0.78
        self._body.append(
            f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle_deg:.1f})">'
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="0.34" stroke-linejoin="round"/>'
            "</g>"
            # Always-upright '+' and '-' signs!
            f'<line x1="{px-s:.2f}" y1="{py:.2f}" x2="{px+s:.2f}" y2="{py:.2f}" stroke="{stroke}" stroke-width="0.34"/>'
            f'<line x1="{px:.2f}" y1="{py-s:.2f}" x2="{px:.2f}" y2="{py+s:.2f}" stroke="{stroke}" stroke-width="0.34"/>'
            f'<line x1="{mx-s:.2f}" y1="{my:.2f}" x2="{mx+s:.2f}" y2="{my:.2f}" stroke="{stroke}" stroke-width="0.34"/>'
        )
        if label:
            self.text(cx + lbl_dx, cy + lbl_dy, label, size_pt=5.2, weight="700", color=stroke, anchor="middle")

    def curly_brace(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        depth: float = 2.6,
        side: str = "left",
        color: str = "#475569",
        stroke_mm: float = 0.30,
    ) -> tuple[float, float]:
        """Calligraphic vector Bezier curly brace '{' or '}' between (x0,y0) and (x1,y1).

        Returns the tip coordinate (tx, ty) for attaching taxonomy arrows or labels cleanly.
        `side` in {'left', 'right'} for vertical braces, or {'top', 'bottom'} for horizontal braces.
        """
        if side in ("left", "right"):
            sgn = -1.0 if side == "left" else 1.0
            ym = (y0 + y1) * 0.5
            xm = x0 + sgn * depth * 0.5
            tip_x = x0 + sgn * depth
            d = (
                f"M {x0:.2f} {y0:.2f} "
                f"C {xm:.2f} {y0:.2f}, {xm:.2f} {ym - (ym-y0)*0.15:.2f}, {tip_x:.2f} {ym:.2f} "
                f"C {xm:.2f} {ym + (y1-ym)*0.15:.2f}, {xm:.2f} {y1:.2f}, {x1:.2f} {y1:.2f}"
            )
            tip = (tip_x, ym)
        else:
            sgn = -1.0 if side == "top" else 1.0
            xm = (x0 + x1) * 0.5
            ym = y0 + sgn * depth * 0.5
            tip_y = y0 + sgn * depth
            d = (
                f"M {x0:.2f} {y0:.2f} "
                f"C {x0:.2f} {ym:.2f}, {xm - (xm-x0)*0.15:.2f} {ym:.2f}, {xm:.2f} {tip_y:.2f} "
                f"C {xm + (x1-xm)*0.15:.2f} {ym:.2f}, {x1:.2f} {ym:.2f}, {x1:.2f} {y1:.2f}"
            )
            tip = (xm, tip_y)
        self._body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke_mm:.2f}" stroke-linecap="round"/>')
        return tip

    def phase_span_bar(
        self,
        x: float,
        y: float,
        w: float,
        h: float = 5.4,
        label: str = "",
        tone: str = "blue",
        size_pt: float = 5.4,
    ) -> None:
        """Clean flat architectural macro-phase bar beneath a center-spine diagram (replaces SaaS column cards)."""
        t = TONES.get(tone, TONES["blue"])
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="0.6" '
            f'fill="{t["band"]}" stroke="{t["stroke"]}" stroke-width="0.26"/>'
        )
        if label:
            self.text(x + w / 2.0, y + h * 0.68, label, size_pt=size_pt, weight="700", color=t["title"], anchor="middle")

    # ---- Epoch B Chip, Memory & RF Instrumentation Primitives ----
    def add_hatch_pattern(
        self,
        pid: str = "hatch_slate",
        color: str = "#94A3B8",
        bg: str = "#F1F5F9",
        spacing: float = 1.6,
        angle_deg: float = 45.0,
        stroke_mm: float = 0.22,
    ) -> str:
        """Register a colorblind-safe diagonal hatch SVG <pattern> for don't-care ('X') or masked cells."""
        self.add_def(
            f'<pattern id="{pid}" width="{spacing:.2f}" height="{spacing:.2f}" '
            f'patternUnits="userSpaceOnUse" patternTransform="rotate({angle_deg:.1f})">'
            f'<rect width="{spacing:.2f}" height="{spacing:.2f}" fill="{bg}"/>'
            f'<line x1="0" y1="0" x2="0" y2="{spacing:.2f}" stroke="{color}" stroke-width="{stroke_mm:.2f}"/>'
            "</pattern>"
        )
        return f"url(#{pid})"

    def rf_frontend_glyph(
        self,
        kind: str,
        cx: float,
        cy: float,
        size: float = 5.4,
        direction: str = "right",
        color: str = "#24527A",
        label: str = "",
    ) -> None:
        """Standardized IEEE RF & mixed-signal symbols: 'pa', 'lna', 'mixer', 'antenna', 'bus_slash'."""
        hs = size * 0.5
        if kind in ("pa", "lna"):
            fill = "#FBECE6" if kind == "pa" else "#EBF3F9"
            if direction == "right":
                pts = f"{cx-hs:.2f},{cy-hs:.2f} {cx-hs:.2f},{cy+hs:.2f} {cx+hs*1.1:.2f},{cy:.2f}"
            else:
                pts = f"{cx+hs:.2f},{cy-hs:.2f} {cx+hs:.2f},{cy+hs:.2f} {cx-hs*1.1:.2f},{cy:.2f}"
            self._body.append(f'<polygon points="{pts}" fill="{fill}" stroke="{color}" stroke-width="0.32" stroke-linejoin="round"/>')
            if label:
                self.text(cx, cy - hs - 1.2, label, size_pt=4.5, weight="700", color=color, anchor="middle")
        elif kind == "mixer":
            d = hs * 0.68
            self._body.append(
                f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{hs:.2f}" fill="#FFFFFF" stroke="{color}" stroke-width="0.34"/>'
                f'<line x1="{cx-d:.2f}" y1="{cy-d:.2f}" x2="{cx+d:.2f}" y2="{cy+d:.2f}" stroke="{color}" stroke-width="0.30"/>'
                f'<line x1="{cx+d:.2f}" y1="{cy-d:.2f}" x2="{cx-d:.2f}" y2="{cy+d:.2f}" stroke="{color}" stroke-width="0.30"/>'
            )
            if label:
                self.text(cx, cy + hs + 2.8, label, size_pt=4.5, weight="700", color=color, anchor="middle")
        elif kind == "antenna":
            s = 1.0 if direction == "right" else -1.0
            self._body.append(
                f'<line x1="{cx:.2f}" y1="{cy:.2f}" x2="{cx+s*3.0:.2f}" y2="{cy:.2f}" stroke="{color}" stroke-width="0.36"/>'
                f'<polygon points="{cx+s*3.0:.2f},{cy:.2f} {cx+s*5.2:.2f},{cy-2.2:.2f} {cx+s*5.2:.2f},{cy+2.2:.2f}" '
                f'fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="0.34" stroke-linejoin="round"/>'
            )
            if label:
                self.text(cx + s * 6.4, cy + 1.0, label, size_pt=4.6, weight="700", color=color, anchor="start" if s > 0 else "end")
        elif kind == "bus_slash":
            self._body.append(
                f'<line x1="{cx-1.0:.2f}" y1="{cy+1.4:.2f}" x2="{cx+1.0:.2f}" y2="{cy-1.4:.2f}" stroke="{color}" stroke-width="0.34"/>'
            )
            if label:
                self.text(cx + 0.6, cy - 1.8, label, size_pt=4.0, weight="700", color=color, anchor="start")

    def tia_stage(
        self,
        cx: float,
        cy: float,
        size: float = 6.8,
        angle_deg: float = 90.0,
        color: str = "#2A7F7D",
        label: str = "TIA",
    ) -> None:
        """Analog Transimpedance Amplifier (op-amp + feedback resistor R_f) for IMC/photodiode front-ends."""
        self.opamp_diff(cx, cy, size=size, angle_deg=angle_deg, fill="#ECF6F5", stroke=color, label="")
        hs = size * 0.5
        # Crisp feedback resistor loop cleanly along the right side of a downward TIA
        fx = cx + hs + 2.0
        self._body.append(
            f'<polyline points="{cx+hs*0.42:.2f},{cy-hs-0.6:.2f} {fx:.2f},{cy-hs-0.6:.2f} {fx:.2f},{cy-1.8:.2f} '
            f'{fx+0.9:.2f},{cy-1.2:.2f} {fx-0.9:.2f},{cy-0.4:.2f} {fx+0.9:.2f},{cy+0.4:.2f} {fx-0.9:.2f},{cy+1.2:.2f} '
            f'{fx:.2f},{cy+1.8:.2f} {fx:.2f},{cy+hs+1.4:.2f} {cx:.2f},{cy+hs+1.4:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="0.30" stroke-linejoin="round"/>'
        )
        if label:
            self.text(cx - hs - 1.6, cy + 0.8, label, size_pt=4.6, weight="700", color=color, anchor="end")

    # ---- Epoch C Frontier Nature / TPAMI / Hardware-Photo Primitives ----
    def hub_boundary_frame(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        tone: str = "slate",
        dashed: bool = True,
        rx: float = 1.8,
        title_pt: float = 6.0,
    ) -> None:
        """Clean Nature-style system-boundary frame separating internal modules from external tools/world."""
        t = TONES.get(tone, TONES["slate"])
        dash_attr = ' stroke-dasharray="1.8,1.1"' if dashed else ""
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
            f'fill="{t["fill"]}" fill-opacity="0.35" stroke="{t["stroke"]}" stroke-width="0.34"{dash_attr}/>'
        )
        if title:
            tw = max(14.0, len(title) * (title_pt * 0.3528) * 0.72 + 5.0)
            self._body.append(
                f'<rect x="{x + 3.0:.2f}" y="{y - 2.2:.2f}" width="{tw:.2f}" height="4.4" '
                f'rx="0.6" fill="#FFFFFF" stroke="none"/>'
            )
            self.text(x + 3.0 + tw * 0.5, y + 0.85, title, size_pt=title_pt, weight="700", color=t["title"], anchor="middle")

    def param_tuple_strip(
        self,
        x: float,
        y: float,
        items: Sequence[tuple[str, str]],
        cell_w: float = 9.5,
        cell_h: float = 5.4,
        tone: str = "blue",
        title: str = "",
    ) -> float:
        """Compact inline mathematical parameter-tuple pill strip (e.g. [x | c | q | s | σ] with sub-labels).

        Inspired by IEEE TPAMI 3DGS Fig. 1: shows compact math symbols inside a clean segmented bar
        with crisp upright role labels directly underneath. Returns total strip width in mm.
        """
        t = TONES.get(tone, TONES["blue"])
        n = max(1, len(items))
        total_w = n * cell_w
        if title:
            self.text(x + total_w * 0.5, y - 1.4, title, size_pt=5.0, weight="700", color=t["title"], anchor="middle")
        self._body.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{total_w:.2f}" height="{cell_h:.2f}" rx="1.0" '
            f'fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.30"/>'
        )
        for idx, (sym, sub) in enumerate(items):
            cx = x + (idx + 0.5) * cell_w
            if idx > 0:
                vx = x + idx * cell_w
                self._body.append(
                    f'<line x1="{vx:.2f}" y1="{y:.2f}" x2="{vx:.2f}" y2="{y + cell_h:.2f}" '
                    f'stroke="{t["stroke"]}" stroke-width="0.22" stroke-opacity="0.75"/>'
                )
            self.text(cx, y + cell_h * 0.68, sym, size_pt=5.4, weight="700", color=t["title"], anchor="middle", italic=True)
            if sub:
                self.text(cx, y + cell_h + 2.5, sub, size_pt=4.4, weight="500", color="#475569", anchor="middle")
        return total_w

    def photo_callout_overlay(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        img_path: str | Path,
        callouts: Sequence[tuple[float, float, float, float, str, str]],
        border_color: str = "#64748B",
        leader_color: str = "#B87A1E",
        dot_r: float = 0.85,
    ) -> None:
        """Embed a real benchtop/hardware/SEM photograph with Nature-style hairline leader callouts.

        Each callout is `(ax_rel, ay_rel, tx, ty, label, anchor)`:
        - `(ax_rel, ay_rel)`: normalized anchor in `[0, 1] x [0, 1]` inside the photo frame
        - `(tx, ty)`: absolute text endpoint in mm (typically outside the photo silhouette)
        - `label`: concise callout text
        - `anchor`: `'start'`, `'middle'`, or `'end'`
        """
        self.embed_png(x, y, w, h, img_path, border_color=border_color)
        for ax_r, ay_r, tx, ty, lbl, anc in callouts:
            ax_mm = x + ax_r * w
            ay_mm = y + ay_r * h
            # Crisp high-contrast haloed hairline leader line so it reads cleanly over dark or light photo pixels
            self._body.append(
                f'<line x1="{ax_mm:.2f}" y1="{ay_mm:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" '
                f'stroke="#FFFFFF" stroke-width="0.62" stroke-opacity="0.82"/>'
                f'<line x1="{ax_mm:.2f}" y1="{ay_mm:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" '
                f'stroke="{leader_color}" stroke-width="0.30"/>'
                f'<circle cx="{ax_mm:.2f}" cy="{ay_mm:.2f}" r="{dot_r:.2f}" '
                f'fill="{leader_color}" stroke="#FFFFFF" stroke-width="0.28"/>'
            )
            dx = 1.2 if anc == "start" else (-1.2 if anc == "end" else 0.0)
            self.text(tx + dx, ty + 0.9, lbl, size_pt=5.0, weight="600", color="#1E293B", anchor=anc)

    # ---- Epoch D Chip & Hardware-Architecture Primitives ----
    def memory_cylinder(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str = "KV Cache",
        tone: str = "teal",
        ghost_h: float = 0.0,
        shrink_label: str = "",
    ) -> None:
        """3D memory/cache/DRAM cylinder with optional ghost-shrunk baseline outline (e.g. ↓67% KV compression)."""
        t = TONES.get(tone, TONES["teal"])
        rx = w * 0.5
        ry = min(2.4, max(1.1, w * 0.14))
        cx = x + rx
        # Optional translucent ghost top showing original uncompressed footprint
        if ghost_h > h + 1.5:
            gy = y + h - ghost_h
            self._body.append(
                f'<path d="M {x:.2f} {y+ry:.2f} V {gy+ry:.2f} A {rx:.2f} {ry:.2f} 0 0 1 {x+w:.2f} {gy+ry:.2f} V {y+ry:.2f}" '
                f'fill="#F8FAFC" fill-opacity="0.7" stroke="#94A3B8" stroke-width="0.26" stroke-dasharray="1.1,0.8"/>'
                f'<ellipse cx="{cx:.2f}" cy="{gy+ry:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" '
                f'fill="#FFFFFF" stroke="#94A3B8" stroke-width="0.24" stroke-dasharray="1.1,0.8"/>'
            )
            if shrink_label:
                self.wire([(x - 2.0, gy + ry), (x - 2.0, y + ry)], color="#C24E2D", width_mm=0.28, arrow_end=True)
                self.text(x - 3.0, (gy + y) * 0.5 + ry, shrink_label, size_pt=4.8, weight="700", color="#C24E2D", anchor="end")
        # Solid cylinder body + top ellipse
        self._body.append(
            f'<path d="M {x:.2f} {y+ry:.2f} V {y+h-ry:.2f} A {rx:.2f} {ry:.2f} 0 0 0 {x+w:.2f} {y+h-ry:.2f} V {y+ry:.2f} Z" '
            f'fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.30"/>'
            f'<ellipse cx="{cx:.2f}" cy="{y+ry:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" '
            f'fill="#FFFFFF" fill-opacity="0.65" stroke="{t["stroke"]}" stroke-width="0.28"/>'
        )
        if label:
            self.text(cx, y + h * 0.56 + ry * 0.4, label, size_pt=5.2, weight="700", color=t["title"], anchor="middle")

    def mini_roofline_plot(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        ridge_frac: float = 0.42,
        title: str = "Roofline",
    ) -> None:
        """Compact IEEE MICRO/ISSCC hardware Roofline conceptual plot (Memory-Bound vs Compute-Bound)."""
        # Clean L-axes with arrowheads
        ox, oy = x + 3.2, y + h - 3.6
        ax_w, ax_h = w - 4.8, h - 6.6
        self.wire([(ox, oy), (ox, oy - ax_h)], color="#334155", width_mm=0.28, arrow_end=True)
        self.wire([(ox, oy), (ox + ax_w, oy)], color="#334155", width_mm=0.28, arrow_end=True)
        # Ridge point coordinates
        rx_pt = ox + ax_w * ridge_frac
        ry_pt = oy - ax_h * 0.78
        # Subtle regime fills (memory-bound warm blush, compute-bound cool slate-blue)
        self._body.append(
            f'<polygon points="{ox:.2f},{oy:.2f} {rx_pt:.2f},{ry_pt:.2f} {rx_pt:.2f},{oy:.2f}" '
            f'fill="#FBECE8" fill-opacity="0.85" stroke="none"/>'
            f'<polygon points="{rx_pt:.2f},{ry_pt:.2f} {ox+ax_w-1.0:.2f},{ry_pt:.2f} {ox+ax_w-1.0:.2f},{oy:.2f} {rx_pt:.2f},{oy:.2f}" '
            f'fill="#EFF5FA" fill-opacity="0.85" stroke="none"/>'
            f'<line x1="{rx_pt:.2f}" y1="{oy:.2f}" x2="{rx_pt:.2f}" y2="{ry_pt:.2f}" stroke="#64748B" stroke-width="0.22" stroke-dasharray="0.9,0.7"/>'
            f'<polyline points="{ox:.2f},{oy:.2f} {rx_pt:.2f},{ry_pt:.2f} {ox+ax_w-1.0:.2f},{ry_pt:.2f}" '
            f'fill="none" stroke="#1E293B" stroke-width="0.45" stroke-linejoin="round"/>'
            f'<circle cx="{rx_pt:.2f}" cy="{ry_pt:.2f}" r="0.95" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.25"/>'
        )
        self.text(rx_pt, ry_pt - 1.5, "Ridge", size_pt=4.4, weight="700", color="#9E371C", anchor="middle")
        self.text(ox + ax_w * 0.5, oy + 2.8, "Arithmetic Intensity", size_pt=4.4, weight="600", color="#334155", anchor="middle")
        self.text(ox - 1.8, oy - ax_h * 0.5, "Perf.", size_pt=4.4, weight="600", color="#334155", anchor="middle", rotate=-90.0)
        if title:
            self.text(ox + ax_w * 0.5, y + 2.2, title, size_pt=4.8, weight="700", color="#0F172A", anchor="middle")

    def req_badge(
        self,
        cx: float,
        cy: float,
        num: int,
        label: str = "",
        tone: str = "teal",
        checked: bool = False,
    ) -> None:
        """Circled requirement/traceability badge (e.g. Req ① or ✓ Req ①) linking problem demands to hardware blocks."""
        t = TONES.get(tone, TONES["teal"])
        r = 1.85
        if checked:
            self._body.append(
                f'<rect x="{cx-r:.2f}" y="{cy-r:.2f}" width="{2*r:.2f}" height="{2*r:.2f}" rx="0.5" '
                f'fill="{t["stroke"]}" stroke="none"/>'
            )
            self.text(cx, cy + 0.9, "✓", size_pt=4.8, weight="700", color="#FFFFFF", anchor="middle")
        else:
            self._body.append(
                f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.28"/>'
            )
            self.text(cx, cy + 0.9, str(num), size_pt=4.6, weight="700", color=t["title"], anchor="middle")
        if label:
            self.text(cx + r + 1.1, cy + 0.9, label, size_pt=5.0, weight="700", color=t["title"], anchor="start")

    # ---- Epoch E Deep Neural Network Architecture Primitives ----
    def tensor_cube(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        depth: float = 2.4,
        grid: tuple[int, int] = (4, 4),
        tone: str = "blue",
        highlight_cells: Sequence[tuple[int, int]] = (),
        crop_box: tuple[float, float, float, float] | None = None,
        label: str = "",
    ) -> None:
        """Crisp 3D gridded tensor / weight matrix cube with optional highlighted entries & dashed Top-r crop box.

        Distilled from IEEE TPAMI MPQ-DMv2: cleanly separates 3D data/weight tensors from 2D operational blocks.
        `highlight_cells`: iterable of `(row, col)` indices filled with deeper accent tone.
        `crop_box`: optional `(rx, ry, rw, rh)` in normalized `[0, 1]` front-face coords for SVD Top-r slicing.
        """
        t = TONES.get(tone, TONES["blue"])
        dx, dy = depth * 0.82, -depth * 0.58
        # Top depth bevel face
        top_pts = f"{x:.2f},{y:.2f} {x+dx:.2f},{y+dy:.2f} {x+w+dx:.2f},{y+dy:.2f} {x+w:.2f},{y:.2f}"
        # Right depth bevel face
        right_pts = f"{x+w:.2f},{y:.2f} {x+w+dx:.2f},{y+dy:.2f} {x+w+dx:.2f},{y+h+dy:.2f} {x+w:.2f},{y+h:.2f}"
        self._body.append(
            f'<polygon points="{top_pts}" fill="{t["band"]}" stroke="{t["stroke"]}" stroke-width="0.24" stroke-linejoin="round"/>'
            f'<polygon points="{right_pts}" fill="{t["stroke"]}" fill-opacity="0.28" stroke="{t["stroke"]}" stroke-width="0.24" stroke-linejoin="round"/>'
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.28"/>'
        )
        rows, cols = max(1, grid[0]), max(1, grid[1])
        cw, ch = w / cols, h / rows
        hl_set = set(highlight_cells)
        for r in range(rows):
            for c_idx in range(cols):
                cx0, cy0 = x + c_idx * cw, y + r * ch
                if (r, c_idx) in hl_set:
                    self._body.append(
                        f'<rect x="{cx0:.2f}" y="{cy0:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
                        f'fill="{t["stroke"]}" fill-opacity="0.72" stroke="none"/>'
                    )
        for r in range(1, rows):
            ly = y + r * ch
            self._body.append(f'<line x1="{x:.2f}" y1="{ly:.2f}" x2="{x+w:.2f}" y2="{ly:.2f}" stroke="{t["stroke"]}" stroke-width="0.16" stroke-opacity="0.55"/>')
        for c_idx in range(1, cols):
            lx = x + c_idx * cw
            self._body.append(f'<line x1="{lx:.2f}" y1="{y:.2f}" x2="{lx:.2f}" y2="{y+h:.2f}" stroke="{t["stroke"]}" stroke-width="0.16" stroke-opacity="0.55"/>')
        if crop_box is not None:
            rx, ry, rw, rh = crop_box
            self._body.append(
                f'<rect x="{x+rx*w:.2f}" y="{y+ry*h:.2f}" width="{rw*w:.2f}" height="{rh*h:.2f}" '
                f'fill="none" stroke="#C24E2D" stroke-width="0.34" stroke-dasharray="1.0,0.7"/>'
            )
        if label:
            self.text(x + w * 0.5, y + h + 3.2, label, size_pt=5.0, weight="700", color=t["title"], anchor="middle")

    def trapezoid_bottleneck(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        narrow_side: str = "right",
        taper: float = 0.24,
        label: str = "",
        tone: str = "amber",
    ) -> None:
        """Canonical deep-learning Encoder / Decoder / LoRA / Bottleneck trapezoid block."""
        t = TONES.get(tone, TONES["blue"])
        if narrow_side == "right":
            dy = h * taper
            pts = f"{x:.2f},{y:.2f} {x+w:.2f},{y+dy:.2f} {x+w:.2f},{y+h-dy:.2f} {x:.2f},{y+h:.2f}"
        elif narrow_side == "left":
            dy = h * taper
            pts = f"{x:.2f},{y+dy:.2f} {x+w:.2f},{y:.2f} {x+w:.2f},{y+h:.2f} {x:.2f},{y+h-dy:.2f}"
        elif narrow_side == "bottom":
            dx = w * taper
            pts = f"{x:.2f},{y:.2f} {x+w:.2f},{y:.2f} {x+w-dx:.2f},{y+h:.2f} {x+dx:.2f},{y+h:.2f}"
        else:  # top
            dx = w * taper
            pts = f"{x+dx:.2f},{y:.2f} {x+w-dx:.2f},{y:.2f} {x+w:.2f},{y+h:.2f} {x:.2f},{y+h:.2f}"
        self._body.append(
            f'<polygon points="{pts}" fill="{t["fill"]}" stroke="{t["stroke"]}" stroke-width="0.30" stroke-linejoin="round"/>'
        )
        if label:
            self.text(x + w * 0.5, y + h * 0.56, label, size_pt=5.2, weight="700", color=t["title"], anchor="middle")

    def curved_arc_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        bulge: float = -7.0,
        color: str = "#24527A",
        dashed: bool = True,
        width_mm: float = 0.34,
        label: str = "",
    ) -> None:
        """Smooth quadratic Bezier arc arrow for self-attention, residual skips, or graph message passing."""
        mid = self._ensure_arrow(color)
        mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        dx, dy = x2 - x1, y2 - y1
        L = max(1e-4, math.hypot(dx, dy))
        # Normal vector perpendicular to chord (x1,y1)->(x2,y2); negative bulge arches upward for L->R chord
        nx, ny = -dy / L, dx / L
        cx, cy = mx + nx * bulge, my + ny * bulge
        dash_attr = ' stroke-dasharray="1.3,0.9"' if dashed else ""
        self._body.append(
            f'<path d="M {x1:.2f} {y1:.2f} Q {cx:.2f} {cy:.2f} {x2:.2f} {y2:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{width_mm:.2f}"{dash_attr} marker-end="url(#{mid})"/>'
        )
        if label:
            # Curve apex at t=0.5 is 0.25*P0 + 0.5*C + 0.25*P1 = 0.5*(M + C)
            ax, ay = 0.5 * (mx + cx), 0.5 * (my + cy) + (-1.4 if bulge < 0 else 2.6)
            self.text(ax, ay, label, size_pt=4.8, weight="700", color=color, anchor="middle")

    def to_svg(self) -> str:
        defs_str = "\n  ".join(self._defs)
        body_str = "\n  ".join(self._body)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width_mm:.2f}mm" height="{self.height_mm:.2f}mm" '
            f'viewBox="0 0 {self.width_mm:.2f} {self.height_mm:.2f}">\n'
            f"  <defs>\n  {defs_str}\n  </defs>\n"
            f'  <rect x="0" y="0" width="{self.width_mm:.2f}" height="{self.height_mm:.2f}" fill="{self.bg}"/>\n'
            f"  {body_str}\n"
            f"</svg>\n"
        )

    def render(self, out_base: str | Path, dpi: int = 300) -> dict[str, str]:
        """Export editable .svg, submission-ready vector .pdf, and crisp raster .png."""
        base = Path(out_base)
        base.parent.mkdir(parents=True, exist_ok=True)
        svg_path = base.with_suffix(".svg")
        pdf_path = base.with_suffix(".pdf")
        png_path = base.with_suffix(".png")

        svg_str = self.to_svg()
        svg_path.write_text(svg_str, encoding="utf-8")

        # Render exact vector PDF via headless Chrome (100% SVG 2.0 + exact Helvetica + markers + tspan)
        w_px = round(self.width_mm * MM_TO_PX, 2)
        h_px = round(self.height_mm * MM_TO_PX, 2)
        with tempfile.TemporaryDirectory() as td:
            html_file = Path(td) / "fig.html"
            html_file.write_text(
                f'<!doctype html><html><head><meta charset="utf-8"><style>'
                f"@page {{ size: {self.width_mm:.2f}mm {self.height_mm:.2f}mm; margin: 0; }}"
                f"html, body {{ margin: 0; padding: 0; width: {w_px}px; height: {h_px}px; overflow: hidden; background: {self.bg}; }}"
                f"svg {{ display: block; width: {self.width_mm:.2f}mm; height: {self.height_mm:.2f}mm; }}"
                f"</style></head><body>{svg_str}</body></html>",
                encoding="utf-8",
            )
            chrome_bin = _find_chrome_bin()
            if chrome_bin:
                cmd = [
                    chrome_bin,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}",
                    f"file://{html_file}",
                ]
                if sys.platform.startswith("linux"):
                    cmd.insert(1, "--no-sandbox")
                subprocess.run(cmd, check=True, capture_output=True)
                if shutil.which("gs"):
                    subprocess.run(
                        [
                            "gs",
                            "-dSAFER",
                            "-dBATCH",
                            "-dNOPAUSE",
                            "-sDEVICE=png16m",
                            f"-r{dpi}",
                            "-dTextAlphaBits=4",
                            "-dGraphicsAlphaBits=4",
                            f"-sOutputFile={png_path}",
                            str(pdf_path),
                        ],
                        check=True,
                        capture_output=True,
                    )
                elif shutil.which("pdftoppm"):
                    stem = png_path.with_suffix("")
                    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(stem)], check=True, capture_output=True)
                elif shutil.which("magick"):
                    subprocess.run(["magick", "-density", str(dpi), str(pdf_path), str(png_path)], check=True, capture_output=True)
                else:
                    raise RuntimeError("Rendered PDF successfully, but could not find 'gs' (Ghostscript), 'pdftoppm', or 'magick' to rasterize PNG.")
            elif shutil.which("rsvg-convert"):
                subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
                subprocess.run(["rsvg-convert", "-d", str(dpi), "-p", str(dpi), "-o", str(png_path), str(svg_path)], check=True)
            elif shutil.which("magick"):
                subprocess.run(["magick", "-density", str(dpi), str(svg_path), str(png_path)], check=True)
                subprocess.run(["magick", str(svg_path), str(pdf_path)], check=True)
            else:
                raise RuntimeError(
                    "No SVG->PDF renderer found. Install Google Chrome / Chromium (plus Ghostscript 'gs' or 'pdftoppm'), "
                    "or set SCI_FIG_CHROME=/path/to/chrome, or install 'librsvg' (rsvg-convert) / ImageMagick."
                )

        return {"svg": str(svg_path), "pdf": str(pdf_path), "png": str(png_path)}
