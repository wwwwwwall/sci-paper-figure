#!/usr/bin/env python3
"""Epoch V — Case V3 (v3.1 Breakthrough: Top-Panorama 3D Monolithic CQD-on-CMOS Imager + Bottom Triple Data!).
Paper: Nature Electronics (2022) — Near-infrared colloidal quantum dot imager with monolithically integrated CMOS ROIC.
Layout: `layout_top_panorama_bottom_triple` (ZERO 2x2 grid!) + Custom 3D Phong Monolithic Pixel Stack + Leader Callouts.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from svg_fig1_composer import SciFigCanvas
from maxfill_layout import (
    Rect,
    audit_svg_typography,
    draw_leader_callout,
    draw_open_panel_header,
    layout_top_panorama_bottom_triple,
    place_plot_maxfill,
    place_text_maxfill,
)
from hybrid_3d_renderer import Iso3DScene
import pub_style
from figure_linter import lint_figure

OUT_DIR = Path(__file__).resolve().parent / "out"


def render_3d_monolithic_cqd_roic(out_png: Path) -> None:
    """Custom Phong-shaded 3D Monolithic PbS-CQD-on-CMOS-ROIC Imager Stack (no flip-chip bumps!)."""
    fig, ax = plt.subplots(figsize=(4.4, 2.55), dpi=380)
    fig.patch.set_facecolor("white")
    sc = Iso3DScene(angle_x_deg=22.0, angle_y_deg=26.0)

    # 1. Silicon CMOS ROIC Wafer Die with 640x512 CTIA pixel circuitry grid
    sc.draw_box(ax, (0.0, 0.0, 0.0), (8.6, 5.4, 1.05), "#2B5B84", edge_color="#0F263B", lw=0.72, zorder=1.0,
                top_grid=(6, 4), grid_color="#D6E6F2", grid_alpha=0.60)

    # 2. Monolithic Top-Metal Pixel Pad Array (Direct BEOL contact — eliminates flip-chip solder bumps!)
    for ix in np.linspace(0.65, 7.25, 5):
        for iy in np.linspace(0.55, 4.15, 3):
            sc.draw_box(ax, (ix, iy, 1.05), (0.85, 0.72, 0.22), "#D99B26", edge_color="#7A4F0E", lw=0.45, zorder=2.0)

    # 3. Hole-Transport / Blocking Buffer Layer (monolithic low-T spin-coat)
    sc.draw_box(ax, (0.35, 0.25, 1.32), (7.9, 4.9, 0.34), "#5D8BB3", edge_color="#1B3B5A", lw=0.58, alpha=0.92, zorder=3.0)

    # 4. Active PbS Colloidal Quantum Dot (CQD) NIR Absorber Layer (400-1,300 nm)
    sc.draw_box(ax, (0.35, 0.25, 1.66), (7.9, 4.9, 0.88), "#B84A2D", edge_color="#6E2411", lw=0.68, zorder=4.0)
    # Subtle colloidal quantum dot nanosphere texture dots on front & top face
    rng = np.random.default_rng(33)
    for _ in range(32):
        qx = rng.uniform(0.6, 8.0)
        qy = rng.uniform(0.4, 4.9)
        sc.draw_dot(ax, (qx, qy, 2.55), s=10, color="#FDE68A", edge="#7F2F18", lw=0.30, zorder=4.4)

    # 5. ZnO Electron Transport Layer (ETL)
    sc.draw_box(ax, (0.35, 0.25, 2.54), (7.9, 4.9, 0.28), "#22A094", edge_color="#0D3D3B", lw=0.55, zorder=5.0)

    # 6. Translucent Top ITO Electrode + Incident NIR Photon Arrows (0.7-1.4 um)
    sc.draw_box(ax, (0.35, 0.25, 2.82), (7.9, 4.9, 0.24), "#CFEAE8", edge_color="#1D6F6C", lw=0.55, alpha=0.68, zorder=6.0)
    for rx, ry in [(2.2, 1.8), (4.2, 2.7), (6.1, 3.6)]:
        sc.draw_line(ax, (rx - 0.6, ry, 4.25), (rx, ry, 3.12), color="#C24E2D", lw=1.6, zorder=7.0)
        sc.draw_dot(ax, (rx, ry, 3.12), s=18, color="#C24E2D", edge="#FFFFFF", lw=0.4, zorder=7.2)

    sc.finalize_axes(ax, pad=0.30)
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    fig.savefig(out_png, dpi=380, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def render_detectivity_spectrum(out_png: Path) -> None:
    """Panel b: Broadband spectral detectivity D* (400-1,300 nm, peak 2.1e12 Jones)."""
    pub_style.apply_venue_style("nature", font_scale=1.34)
    fig, ax = plt.subplots(figsize=(2.68, 1.82), dpi=360)
    fig.patch.set_facecolor("white")

    wl = np.linspace(400, 1420, 220)
    d_star = 1.65e12 * np.exp(-((wl - 980) / 360) ** 2) + 0.65e12 * np.exp(-((wl - 1160) / 115) ** 2)
    d_star *= 1.0 / (1.0 + np.exp((wl - 1310) / 22.0))
    d_star = 2.10e12 * (d_star / np.max(d_star))
    peak_wl = wl[int(np.argmax(d_star))]

    ax.axvspan(700, 1300, color="#FDF3EF", alpha=0.65, zorder=0)
    ax.plot(wl, d_star / 1e12, color="#1D6F6C", lw=2.0, zorder=3)
    ax.fill_between(wl, 0, d_star / 1e12, color="#CFEAE8", alpha=0.55, zorder=1)
    ax.scatter([peak_wl], [2.10], s=34, color="#C24E2D", edgecolor="white", lw=0.45, zorder=5)
    ax.text(760, 2.28, "Peak $2.1\\times 10^{12}$\nJones", fontsize=8.0, fontweight="bold", color="#9C4228", ha="center", va="top")
    ax.text(1000, 0.18, "SWIR / NIR", fontsize=7.8, fontweight="bold", color="#9C4228", ha="center")

    ax.set_xlabel("Wavelength (nm)", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_ylabel("$D^*$ ($10^{12}$ Jones)", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_xlim(380, 1420)
    ax.set_ylim(0, 2.48)
    ax.tick_params(labelsize=7.8, direction="in", length=2.4, width=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.subplots_adjust(left=0.22, right=0.97, top=0.95, bottom=0.27)
    fig.savefig(out_png, dpi=360, facecolor="white")
    plt.close(fig)


def render_ldr_bandwidth_plot(out_png: Path) -> None:
    """Panel c: Linear Dynamic Range (>100 dB) & 140 kHz -3dB bandwidth."""
    pub_style.apply_venue_style("nature", font_scale=1.34)
    fig, ax = plt.subplots(figsize=(2.76, 1.82), dpi=360)
    fig.patch.set_facecolor("white")

    irr = np.logspace(-7, -1.5, 40)
    j_ph = 0.35 * irr
    ax.loglog(irr, j_ph, color="#2B5B84", lw=2.0, zorder=3)
    ax.scatter(irr[::4], j_ph[::4] * np.random.default_rng(5).uniform(0.92, 1.08, 10), s=22, color="#1D6F6C", edgecolor="white", lw=0.4, zorder=4)
    ax.text(2.5e-7, 2e-3, "LDR > 100 dB\n$f_{-3\\mathrm{dB}} = 140$ kHz", fontsize=8.2, fontweight="bold", color="#1B3B5A",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#EFF5FA", edgecolor="#2B5B84", lw=0.65))

    ax.set_xlabel("Irradiance (W cm$^{-2}$)", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_ylabel("$J_{\\mathrm{ph}}$ (A cm$^{-2}$)", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_xlim(8e-8, 5e-2)
    ax.set_ylim(1e-8, 3e-2)
    ax.tick_params(labelsize=7.6, direction="in", length=2.4, width=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, which="major", ls=":", lw=0.4, alpha=0.5)

    fig.subplots_adjust(left=0.25, right=0.97, top=0.95, bottom=0.27)
    fig.savefig(out_png, dpi=360, facecolor="white")
    plt.close(fig)


def render_mtf_resolution_plot(out_png: Path) -> None:
    """Panel d: 640x512 Imager MTF spatial resolution curve (40 lp/mm @ MTF50)."""
    pub_style.apply_venue_style("nature", font_scale=1.34)
    fig, ax = plt.subplots(figsize=(2.68, 1.82), dpi=360)
    fig.patch.set_facecolor("white")

    sf = np.linspace(0, 75, 180)
    mtf_mon = np.exp(-((sf / 48.0) ** 1.65))
    mtf_flip = np.exp(-((sf / 29.0) ** 1.55))

    ax.axhline(0.50, color="#94A3B8", lw=0.9, ls="--", zorder=1)
    ax.axvline(40.0, ymax=0.52, color="#C24E2D", lw=1.0, ls=":", zorder=2)
    ax.plot(sf, mtf_flip, color="#94A3B8", lw=1.5, ls="--", label="Flip-chip")
    ax.plot(sf, mtf_mon, color="#C24E2D", lw=2.1, label="Monolithic")
    ax.scatter([40.0], [0.50], s=36, color="#C24E2D", zorder=5)
    ax.text(42.5, 0.56, "40 lp/mm\n(640×512)", fontsize=8.0, fontweight="bold", color="#9C4228")

    ax.set_xlabel("Spatial freq. (lp/mm)", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_ylabel("MTF", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_xlim(0, 72)
    ax.set_ylim(0, 1.06)
    ax.tick_params(labelsize=7.8, direction="in", length=2.4, width=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=7.6, loc="lower left", handletextpad=0.3)

    fig.subplots_adjust(left=0.21, right=0.97, top=0.95, bottom=0.27)
    fig.savefig(out_png, dpi=360, facecolor="white")
    plt.close(fig)


def draw_band_alignment_schematic(c: SciFigCanvas, r: Rect) -> None:
    """Right-side of Panoramic Panel a: Photodiode Energy Band Diagram (ITO / ZnO / PbS CQD / HTL / CMOS M_top)."""
    x0, y0, w, h = r.x, r.y, r.w, r.h
    place_text_maxfill(c, Rect(x0, y0, w, 5.8), "CMOS-compatible band alignment", max_pt=10.2, min_pt=8.6, color="#1B3B5A", max_lines=1)

    # 5 energy bands across width
    by = y0 + 7.2
    bh = h - 14.5
    layers = [
        ("ITO", 0.14, 0.34, 0.42, "#CFEAE8", "#1D6F6C"),
        ("ZnO", 0.20, 0.24, 0.84, "#A7D9D5", "#144D4C"),
        ("PbS\nCQD", 0.32, 0.28, 0.68, "#F4D9D0", "#C24E2D"),
        ("HTL", 0.18, 0.14, 0.56, "#DCE9F4", "#2B5B84"),
        ("ROIC", 0.16, 0.44, 0.52, "#F5E7CC", "#B47B1B"),
    ]
    cx = x0 + 1.0
    uw = w - 2.0
    for lbl, frac, top_f, bot_f, fc, sc in layers:
        lw = uw * frac
        ry = by + bh * top_f
        rh = max(4.0, bh * (bot_f - top_f))
        c.raw(f'<rect x="{cx+0.5:.2f}" y="{ry:.2f}" width="{lw-1.0:.2f}" height="{rh:.2f}" rx="0.6" fill="{fc}" stroke="{sc}" stroke-width="0.52"/>')
        place_text_maxfill(c, Rect(cx, by + bh + 1.0, lw, 6.2), lbl, max_pt=9.6, min_pt=8.2, color=sc, max_lines=2)
        cx += lw

    # Electron & Hole drift arrows inside PbS CQD absorber
    pb_cx = x0 + 1.0 + uw * (0.14 + 0.20 + 0.16)
    c.wire([(pb_cx, by + bh * 0.35), (pb_cx - 12.0, by + bh * 0.28)], color="#1D6F6C", width_mm=0.72, arrow_end=True)
    c.wire([(pb_cx, by + bh * 0.62), (pb_cx + 12.5, by + bh * 0.50)], color="#C24E2D", width_mm=0.72, arrow_end=True)
    place_text_maxfill(c, Rect(x0 + 2.0, by + 0.5, 22.0, 5.4), "e^{-} → ITO", max_pt=9.4, min_pt=8.4, color="#144D4C", align="left", max_lines=1)
    place_text_maxfill(c, Rect(x0 + w - 26.0, by + 0.5, 24.0, 5.4), "h^{+} → ROIC", max_pt=9.4, min_pt=8.4, color="#9C4228", align="right", max_lines=1)


def build() -> Path:
    c = SciFigCanvas(width_mm=183.0, height_mm=112.0, venue="nature")
    page = Rect(2.0, 1.8, 179.0, 108.4)
    # TOP PANORAMA HERO (100% width) + BOTTOM TRIPLE DATA (Zero 2x2 template!)
    panels = layout_top_panorama_bottom_triple(page, top_ratio=0.55, bot_ratios=(0.33, 0.34, 0.33), gap_x=3.0, gap_y=3.2)

    hy = panels["a"].y2 + 1.6
    c.raw(f'<line x1="2.2" y1="{hy:.2f}" x2="180.8" y2="{hy:.2f}" stroke="#E2E8F0" stroke-width="0.30"/>')

    with tempfile.TemporaryDirectory() as td:
        p_3d = Path(td) / "v3_3d_cqd.png"
        p_d = Path(td) / "v3_dstar.png"
        p_ldr = Path(td) / "v3_ldr.png"
        p_mtf = Path(td) / "v3_mtf.png"
        render_3d_monolithic_cqd_roic(p_3d)
        render_detectivity_spectrum(p_d)
        render_ldr_bandwidth_plot(p_ldr)
        render_mtf_resolution_plot(p_mtf)

        # Panel a: Full-width Panoramic Hero (3D Monolithic Stack + Frameless Leader Callouts + Band Diagram)
        ba = draw_open_panel_header(c, panels["a"], "a", "Monolithic PbS CQD photodiode integrated directly on CMOS ROIC", header_h=6.8, letter_pt=12.0, title_pt=10.5, tone="blue")
        left_hero, right_band = ba.hsplit([0.62, 0.38], gap=3.0)

        # Left 3D stack centered with leader callouts on both flanks
        img_r = Rect(left_hero.x + 28.0, left_hero.y + 1.0, left_hero.w - 54.0, left_hero.h - 2.0)
        place_plot_maxfill(c, img_r, p_3d, fill_ratio=0.98)

        # Frameless Leader Callouts (left flank & right flank)
        draw_leader_callout(
            c, (img_r.x + img_r.w * 0.30, img_r.y + img_r.h * 0.22),
            Rect(left_hero.x, left_hero.y + 2.0, 26.5, 11.5),
            "NIR light\n(0.4–1.3 μm)", color="#9C4228", align="right", max_pt=10.2, min_pt=8.6,
        )
        draw_leader_callout(
            c, (img_r.x + img_r.w * 0.14, img_r.y + img_r.h * 0.50),
            Rect(left_hero.x, left_hero.y + 19.0, 26.5, 11.5),
            "PbS CQD\nabsorber", color="#9C4228", align="right", max_pt=10.2, min_pt=8.6,
        )
        draw_leader_callout(
            c, (img_r.x + img_r.w * 0.25, img_r.y + img_r.h * 0.69),
            Rect(left_hero.x, left_hero.y + 36.0, 26.5, 12.0),
            "CMOS ROIC\n(no flip-chip)", color="#1B3B5A", align="right", attach="right", max_pt=10.2, min_pt=8.6,
        )

        draw_leader_callout(
            c, (img_r.x + img_r.w * 0.78, img_r.y + img_r.h * 0.32),
            Rect(img_r.x2 + 1.0, left_hero.y + 5.0, 25.0, 11.5),
            "ITO / ZnO\ntop ETL", color="#144D4C", align="left", max_pt=10.2, min_pt=8.6,
        )
        draw_leader_callout(
            c, (img_r.x + img_r.w * 0.84, img_r.y + img_r.h * 0.68),
            Rect(img_r.x2 + 1.0, left_hero.y + 29.0, 25.0, 12.0),
            "BEOL pixel\npads (640×512)", color="#7A4F0E", align="left", max_pt=10.2, min_pt=8.6,
        )

        # Right side of Panel a: Band Alignment Diagram
        draw_band_alignment_schematic(c, right_band.inset(0.5, 0.8))

        # Bottom Triple Quantitative Panels (b, c, d)
        bb = draw_open_panel_header(c, panels["b"], "b", "Broadband detectivity", header_h=6.6, letter_pt=11.5, title_pt=10.0, tone="teal")
        place_plot_maxfill(c, bb.inset(0.1, 0.1), p_d)

        bc = draw_open_panel_header(c, panels["c"], "c", "Linear dynamic range", header_h=6.6, letter_pt=11.5, title_pt=10.0, tone="blue")
        place_plot_maxfill(c, bc.inset(0.1, 0.1), p_ldr)

        bd = draw_open_panel_header(c, panels["d"], "d", "Imager MTF resolution", header_h=6.6, letter_pt=11.5, title_pt=10.0, tone="vermilion")
        place_plot_maxfill(c, bd.inset(0.1, 0.1), p_mtf)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_base = OUT_DIR / "gl_v3_cqd_cmos_imager"
    c.render(out_base, dpi=300)
    return out_base.with_suffix(".png")


if __name__ == "__main__":
    png = build()
    typo = audit_svg_typography(png.with_suffix(".svg"))
    res = lint_figure(png, venue="nature", role="fig1")
    print(f"V3 (v3.1 Top-Panorama + 3D CQD ROIC): {res['verdict']} ({res['score']}/100) | SVG typo={typo}")
    for g in res["checks"]:
        if g["status"] != "PASS":
            print(" ", g)
