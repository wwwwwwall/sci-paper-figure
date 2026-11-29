#!/usr/bin/env python3
"""
Showcase 3: IEEE TPAMI / ICLR Panoramic Paradigm-Diff Architecture + Pareto & Ablation Figure (181.8 x 96 mm).

Demonstrates:
  (a) Clean top-tier Paradigm-Diff stack comparing Conventional Two-Stage Calibration (neutral slate + crimson ×)
      vs Proposed Physics-Guided Joint Solver (restrained cobalt hero + inline Bode mini-waveform + Manhattan routing)
  (b) Embedded 600 DPI Runtime-vs-RMSE Pareto Frontier matching IEEE serif typography
  (c) Embedded 600 DPI Component Ablation bar+value chart with whisper-light horizontal guides
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from pub_style import (  # noqa: E402
    NEUTRALS,
    apply_venue_style,
    box_axes,
    draw_pareto_frontier,
    subtle_ygrid,
)
from svg_fig1_composer import SciFigCanvas  # noqa: E402

HERO_BLUE = "#255C99"
HERO_RED = "#C84B31"
HERO_TEAL = "#2F7D6D"
SLATE_DARK = "#334155"
SLATE_MID = "#64748B"


def render_subpanel_b(out_png: Path) -> None:
    apply_venue_style("tpami", font_scale=0.92)
    fig, ax = plt.subplots(figsize=(84.0 / 25.4, 41.0 / 25.4), facecolor="#FFFFFF")
    box_axes(ax, ticks_in=True)

    baselines = [
        (48.0, 9.6, "Tikhonov", 5, 1),
        (135.0, 7.1, "ADMM-TV", 0, 7),
        (260.0, 5.9, "UNet-2D", 0, 7),
        (19.0, 11.8, "Wiener", 5, 0),
        (88.0, 6.8, "PINN-Base", -5, -7),
        (330.0, 3.85, "Offline FEM", -4, 6),
    ]
    ours_t, ours_e = 12.4, 4.35

    xs = [b[0] for b in baselines] + [ours_t]
    ys = [b[1] for b in baselines] + [ours_e]
    draw_pareto_frontier(ax, xs, ys, maximize_x=False, maximize_y=False, color=HERO_BLUE)

    for rt, err, lbl, dx, dy in baselines:
        ax.scatter([rt], [err], s=22, facecolors="#FFFFFF", edgecolors=SLATE_MID, linewidths=0.85, zorder=3)
        ha_v = "center" if dx == 0 else ("left" if dx > 0 else "right")
        va_v = "bottom" if dy > 3 else ("top" if dy < -3 else "center")
        ax.annotate(lbl, xy=(rt, err), xytext=(dx, dy), textcoords="offset points",
                    fontsize=6.0, color=SLATE_MID, ha=ha_v, va=va_v)

    ax.scatter([ours_t], [ours_e], s=56, marker="D", facecolors=HERO_BLUE, edgecolors="#102A43", linewidths=0.5, zorder=5)
    ax.annotate("Ours (12.4 ms, 4.35 nm)", xy=(ours_t, ours_e), xytext=(4, 7), textcoords="offset points",
                fontsize=6.3, fontweight="bold", color=HERO_BLUE, ha="left", va="bottom")

    ax.set_xscale("log")
    ax.set_xlim(7.0, 440.0)
    ax.set_ylim(2.8, 13.5)
    ax.set_xlabel("Inference latency per frame (ms)")
    ax.set_ylabel("Reconstruction RMSE (nm)")
    fig.tight_layout(pad=0.32)
    fig.savefig(out_png, dpi=600, facecolor="#FFFFFF")
    plt.close(fig)


def render_subpanel_c(out_png: Path) -> None:
    apply_venue_style("tpami", font_scale=0.92)
    fig, ax = plt.subplots(figsize=(85.0 / 25.4, 41.0 / 25.4), facecolor="#FFFFFF")
    subtle_ygrid(ax)

    labels = ["Base\nsolver", "+ Thermal\nkernel", "+ Cross-\nchannel", "+ Lag\nprior (Full)"]
    means = [9.42, 7.18, 5.54, 4.35]
    stds = [0.62, 0.48, 0.36, 0.24]
    colors = ["#CBD5E1", "#94A3B8", "#5B8DB8", HERO_BLUE]

    x = np.arange(len(labels))
    bars = ax.bar(x, means, width=0.52, color=colors, edgecolor=SLATE_DARK, linewidth=0.55, zorder=3)
    ax.errorbar(x, means, yerr=stds, fmt="none", ecolor=SLATE_DARK, elinewidth=0.75, capsize=0, zorder=4)

    for xi, m, s in zip(x, means, stds):
        ax.text(xi, m + s + 0.35, f"{m:.2f}", ha="center", va="bottom",
                fontsize=6.3, fontweight="bold" if xi == 3 else "normal",
                color=HERO_BLUE if xi == 3 else NEUTRALS["ink"])

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=6.3)
    ax.set_ylim(0, 11.8)
    ax.set_ylabel("Trench RMSE (nm)")
    fig.tight_layout(pad=0.32)
    fig.savefig(out_png, dpi=600, facecolor="#FFFFFF")
    plt.close(fig)


def build_tpami_figure(out_base: Path) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as td:
        png_b = Path(td) / "sub_b.png"
        png_c = Path(td) / "sub_c.png"
        render_subpanel_b(png_b)
        render_subpanel_c(png_c)

        c = SciFigCanvas.for_venue("tpami", cols="double", height_mm=96.0)

        # ================== TOP TIER (a): Comparative Paradigm-Diff Stack ==================
        c.panel_label("a", 2.5, 5.8, size_pt=8.2)
        c.panel_subtitle(10.0, 5.7, "Paradigm comparison: decoupled calibration vs. physics-guided joint solver", size_pt=7.2)

        # Row 1: Conventional Two-Stage (muted neutral gray/slate)
        c.group_zone(3.5, 8.2, 174.8, 17.8, label="Conventional two-stage pipeline (decoupled)", fill="#F8FAFC", stroke="#CBD5E1", dashed=True, rx=1.2)
        c.module_box(7.0, 13.8, 28.0, 9.8, "Raw Dual Scans", "z(x,y), ΔV_{th}(x,y)", tone="white", rx=0.8, title_pt=6.1, sub_pt=5.3, stroke_mm=0.26)
        c.module_box(45.5, 13.8, 34.0, 9.8, "Independent Deconv.", "Fixed Gaussian PSF", tone="neutral", rx=0.8, title_pt=6.1, sub_pt=5.3, stroke_mm=0.26)
        c.module_box(92.0, 13.8, 35.0, 9.8, "Post-hoc Registration", "Rigid shift heuristic", tone="neutral", rx=0.8, title_pt=6.1, sub_pt=5.3, stroke_mm=0.26)
        c.module_box(142.0, 13.8, 32.5, 9.8, "Drifted Profile", "Residual lag bias", tone="vermilion", rx=0.8, title_pt=6.1, sub_pt=5.3, stroke_mm=0.26)

        c.wire([(35.0, 18.7), (45.2, 18.7)], color=SLATE_MID, width_mm=0.30, arrow_end=True)
        c.wire([(79.5, 18.7), (91.7, 18.7)], color=SLATE_MID, width_mm=0.30, arrow_end=True)
        c.wire([(127.0, 18.7), (141.7, 18.7)], color=SLATE_MID, width_mm=0.30, arrow_end=True)
        # Compact red cross signaling structural bottleneck
        c.text(85.6, 17.5, "×", size_pt=8.5, weight="700", color=HERO_RED, anchor="middle")
        c.text(85.6, 22.8, "Uncoupled", size_pt=5.0, color=HERO_RED, anchor="middle")

        # Row 2: Proposed Physics-Guided Joint Solver (Ours) — locked left input & right output edges!
        c.group_zone(3.5, 28.2, 174.8, 22.5, label="Proposed physics-guided joint solver (Ours)", fill="#F4F8FC", stroke=HERO_BLUE, dashed=False, rx=1.2)
        c.module_box(7.0, 34.0, 28.0, 12.2, "Raw Dual Scans", "z(x,y), ΔV_{th}(x,y)", tone="white", rx=0.8, title_pt=6.1, sub_pt=5.3, stroke_mm=0.28)
        c.module_box(43.5, 34.0, 37.0, 12.2, "Differentiable Kernel", "h_{th}(τ; θ) · 1-step", tone="blue", rx=0.8, header_band=True, title_pt=6.0, sub_pt=5.3, stroke_mm=0.30)

        # Inline Frequency-Response Micro-Block (TPAMI/ICLR idiom from B12!)
        c.module_box(88.5, 34.0, 42.0, 12.2, "", "", tone="white", rx=0.8, stroke_mm=0.28)
        c.text(109.5, 36.8, "Cross-Channel Spectral Prior", size_pt=5.6, weight="600", color="#1B3B5A", anchor="middle")
        fx = np.linspace(0, 1, 50)
        mag1 = 1.0 / np.sqrt(1.0 + (fx / 0.38) ** 4)
        mag2 = 1.0 / np.sqrt(1.0 + (fx / 0.65) ** 4)
        c.mini_waveform(92.0, 38.0, 35.0, 6.8, fx, mag1, color=HERO_BLUE, fill_under=True, y2=mag2, color2=HERO_TEAL)

        c.module_box(142.0, 34.0, 32.5, 12.2, "Joint Estimate (Ours)", "z*(x), ΔV*(x) · 4.35 nm", tone="teal", rx=0.8, left_stripe=True, title_pt=6.0, sub_pt=5.2, stroke_mm=0.32)

        c.wire([(35.0, 40.1), (43.2, 40.1)], color=HERO_BLUE, width_mm=0.36, arrow_end=True)
        c.wire([(80.5, 40.1), (88.2, 40.1)], color=HERO_BLUE, width_mm=0.36, arrow_end=True)
        c.wire([(130.5, 40.1), (141.7, 40.1)], color=HERO_TEAL, width_mm=0.36, arrow_end=True)

        # Crisp orthogonal closed-loop gradient update path along bottom of row 2
        c.wire([(109.5, 46.2), (109.5, 48.8), (62.0, 48.8), (62.0, 46.5)], color=HERO_BLUE, width_mm=0.28, dashed=True, arrow_end=True, corner_r=0.8)
        c.wire_break_label(85.8, 48.8, "∇_{θ} L_{phys}", color=HERO_BLUE, size_pt=5.3, bg="#F4F8FC")

        # ================== BOTTOM TIER (b) & (c): Embedded 600 DPI Quantitative Proof ==================
        c.panel_label("b", 2.5, 56.2, size_pt=8.2)
        c.embed_png(5.0, 53.2, 84.0, 41.0, png_b)

        c.panel_label("c", 92.5, 56.2, size_pt=8.2)
        c.embed_png(95.0, 53.2, 85.0, 41.0, png_c)

        return c.render(out_base, dpi=300)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "out" / "showcase3_tpami_iclr_arch_pareto"
    files = build_tpami_figure(out)
    print("Generated Showcase 3:", files)
