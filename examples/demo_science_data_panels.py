#!/usr/bin/env python3
"""
Showcase 2: Science Double-Column 4-Panel Experimental Data Figure (184 x 118 mm).

Encodes top-journal quantitative idioms discovered across 1,205 real data figures:
  A) Parametric bias sweep with single monochrome luminance ramp + sweep arrow (zero legend clutter)
  B) Unsmoothed raw 48x48 experimental 2D scan map (interpolation='nearest', zero-white diverging cmap,
     calibrated scale bar, shared single colorbar) + coordinate-registered 1D cross-section profile
  C) Log-log noise PSD with CI ribbons, thermal floor line, slope triangle (∝ f^-1), and direct labels
  D) Multi-die statistical box + raw jittered strip distribution + significance brackets (n=24 dies)
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from pub_style import (  # noqa: E402
    NEUTRALS,
    add_scalebar,
    add_significance_bracket,
    add_slope_triangle,
    add_sweep_arrow,
    apply_venue_style,
    box_axes,
    direct_label,
    figure_for_venue,
    monochrome_ramp,
    panel_label,
    plot_measured_and_fit,
    plot_unsmoothed_map,
    plot_with_ci,
    save_pub_figure,
    subtle_ygrid,
)

HERO_BLUE = "#1F4E79"
HERO_RED = "#B83A2D"
HERO_TEAL = "#2F7D6D"
SLATE = "#64748B"


def build_science_data_figure(out_base: Path) -> dict[str, str]:
    apply_venue_style("science", font_scale=1.0)
    rng = np.random.default_rng(42)
    fig = figure_for_venue("science", cols="double", height_mm=118.0)

    outer = gridspec.GridSpec(
        2, 2, figure=fig,
        left=0.075, right=0.965, top=0.94, bottom=0.085,
        wspace=0.28, hspace=0.33,
    )

    # =================== PANEL A: Parametric Bias Sweep (Zero 5-row Legend!) ===================
    axA = fig.add_subplot(outer[0, 0])
    box_axes(axA, ticks_in=True)
    vg = np.linspace(-0.4, 1.2, 180)
    vds_list = [0.02, 0.08, 0.25, 0.6, 1.2]
    ramp = monochrome_ramp(len(vds_list), "blue")

    for i, (vds, col) in enumerate(zip(vds_list, ramp)):
        # Realistic subthreshold + well-separated saturation plateaus across V_DS
        sub = 1.2e-11 * np.exp((vg + 0.15) / 0.048)
        sat = 4.2e-5 * (vds ** 0.95) * np.log1p(np.exp((vg - 0.14) / 0.08)) ** 1.15
        id_fit = 1.0 / (1.0 / (sub + 1e-12) + 1.0 / (sat + 1e-12)) + 2.2e-12
        if i == len(vds_list) - 1:
            idx = np.linspace(4, len(vg) - 5, 22, dtype=int)
            id_meas = id_fit[idx] * np.exp(rng.normal(0, 0.08, size=len(idx)))
            plot_measured_and_fit(axA, vg[idx], id_meas, vg, id_fit, color=col, marker="o")
        else:
            axA.plot(vg, id_fit, color=col, linewidth=1.15, zorder=3)

    axA.set_yscale("log")
    axA.set_xlim(-0.4, 1.2)
    axA.set_ylim(1e-12, 6e-4)
    axA.set_xlabel(r"Gate voltage $V_{\mathrm{GS}}$ (V)")
    axA.set_ylabel(r"Drain current $I_{\mathrm{D}}$ (A)")
    add_sweep_arrow(axA, 0.72, 1.8e-6, 0.72, 2.2e-4, r"$V_{\mathrm{DS}}: 0.02 \rightarrow 1.2\,\mathrm{V}$", color=HERO_BLUE, label_offset_pt=(5, -6))
    axA.text(-0.34, 1.2e-4, r"$SS = 68\,\mathrm{mV\,dec^{-1}}$" + "\n" + r"$I_{\mathrm{on}}/I_{\mathrm{off}} > 10^7$", fontsize=5.9, color=NEUTRALS["ink"], va="top")
    panel_label(axA, "A", venue="science", x=-0.16, y=1.05)

    # =================== PANEL B: Unsmoothed 2D Raw Scan Map + Coordinated 1D Cut ===================
    subB = gridspec.GridSpecFromSubplotSpec(
        2, 2, subplot_spec=outer[0, 1],
        height_ratios=[1.0, 2.6], width_ratios=[1.0, 0.055],
        hspace=0.08, wspace=0.06,
    )
    axB_prof = fig.add_subplot(subB[0, 0])
    axB_map = fig.add_subplot(subB[1, 0], sharex=axB_prof)
    axB_cbar = fig.add_subplot(subB[1, 1])

    # Synthesize realistic discrete 48x48 experimental thermovoltage scan (dual trench array + slight noise)
    n_grid = 48
    xs_g = np.linspace(-1.2, 1.2, n_grid)
    ys_g = np.linspace(-0.8, 0.8, n_grid)
    XX, YY = np.meshgrid(xs_g, ys_g)
    field = (
        16.0 * np.exp(-((XX + 0.42) / 0.22) ** 2) * np.exp(-((YY) / 0.55) ** 2)
        - 14.5 * np.exp(-((XX - 0.42) / 0.22) ** 2) * np.exp(-((YY) / 0.55) ** 2)
        + rng.normal(0, 0.95, size=(n_grid, n_grid))
    )
    im = plot_unsmoothed_map(axB_map, field, cmap="pub_div", diverging_zero=True, extent=[-1.2, 1.2, -0.8, 0.8])
    axB_map.axhline(0.0, color="#111827", linestyle="--", linewidth=0.65, alpha=0.85)
    add_scalebar(axB_map, 0.5, "500 nm", loc="lower right", color="#111827", bar_height_frac=0.032)
    axB_map.set_xlabel(r"$x$ ($\mu$m)")
    axB_map.set_ylabel(r"$y$ ($\mu$m)")

    cb = fig.colorbar(im, cax=axB_cbar)
    cb.outline.set_linewidth(0.55)
    cb.ax.tick_params(labelsize=5.8, length=2.2, width=0.55)
    cb.set_label(r"$\Delta V_{\mathrm{th}}$ ($\mu$V)", fontsize=6.2, labelpad=2.5)

    # Coordinate-registered 1D line cut along y=0
    mid_row = n_grid // 2
    axB_prof.axhline(0.0, color=NEUTRALS["grid"], linewidth=0.55, zorder=0)
    axB_prof.step(xs_g, field[mid_row], where="mid", color=HERO_BLUE, linewidth=1.1)
    axB_prof.set_ylabel(r"$\Delta V_{\mathrm{th}}$", fontsize=6.0)
    axB_prof.tick_params(labelbottom=False, labelsize=5.8)
    axB_prof.set_yticks([-15, 0, 15])
    axB_prof.set_ylim(-20, 21)
    axB_prof.text(-1.14, 13.5, r"$y = 0$ raw slice", fontsize=5.6, color=SLATE)
    panel_label(axB_prof, "B", venue="science", x=-0.16, y=1.14)

    # =================== PANEL C: Log-Log Noise PSD + Slope Triangle + Thermal Floor ===================
    axC = fig.add_subplot(outer[1, 0])
    box_axes(axC, ticks_in=True)
    freq = np.logspace(0, 5, 160)
    psd_open = np.sqrt((68.0 / freq ** 0.52) ** 2 + 4.8 ** 2)
    psd_chop = np.sqrt((5.4 / freq ** 0.48) ** 2 + 1.85 ** 2)
    err_open = psd_open * 0.14
    err_chop = psd_chop * 0.11

    axC.axhline(1.85, color=HERO_TEAL, linestyle=":", linewidth=0.75, zorder=1)
    axC.text(1.4, 1.50, r"Thermal floor $1.85\,\mathrm{nV\,Hz^{-1/2}}$", fontsize=5.6, color=HERO_TEAL, va="top")

    plot_with_ci(axC, freq, psd_open, err_open, color=SLATE, is_hero=False, linestyle="--")
    plot_with_ci(axC, freq, psd_chop, err_chop, color=HERO_RED, is_hero=True, linestyle="-")

    # Clean slope triangle in open whitespace below curve (zero text-line collision)
    add_slope_triangle(axC, 4.5, 45.0, 26.0, -0.5, r"$\propto f^{-1/2}$", color=SLATE, above=False)

    direct_label(axC, 1.8e4, 5.2, "Unchopped AFE", SLATE, dx_pt=-4, dy_pt=7, ha="right", size_pt=5.8)
    direct_label(axC, 1.8e4, 2.05, "Chopper ASIC (Ours)", HERO_RED, dx_pt=-4, dy_pt=6, ha="right", bold=True, size_pt=5.8)

    axC.set_xscale("log")
    axC.set_yscale("log")
    axC.set_xlim(1.0, 1e5)
    axC.set_ylim(1.0, 120.0)
    axC.set_xlabel("Frequency $f$ (Hz)")
    axC.set_ylabel(r"Noise PSD ($\mathrm{nV\,Hz^{-1/2}}$)")
    panel_label(axC, "C", venue="science", x=-0.16, y=1.05)

    # =================== PANEL D: Statistical Multi-Die Distribution + Significance Brackets ===================
    axD = fig.add_subplot(outer[1, 1])
    subtle_ygrid(axD)
    groups = [
        ("Raw\nscan", rng.normal(14.8, 2.1, 24), "#94A3B8"),
        ("RC\nfilter", rng.normal(10.6, 1.7, 24), "#64748B"),
        ("Wiener\ndeconv.", rng.normal(7.9, 1.3, 24), HERO_TEAL),
        ("Joint ASIC\n(Ours)", rng.normal(4.6, 0.75, 24), HERO_BLUE),
    ]
    positions = np.arange(len(groups))
    for i, (lbl, vals, col) in enumerate(groups):
        # Jittered raw individual die points (transparent, showing real n=24 spread!)
        xj = i + rng.uniform(-0.16, 0.16, size=len(vals))
        axD.scatter(xj, vals, s=8.5, facecolors=col, edgecolors="none", alpha=0.38, zorder=2)
        q25, med, q75 = np.percentile(vals, [25, 50, 75])
        lo, hi = np.percentile(vals, [5, 95])
        axD.vlines(i, lo, hi, color=col, linewidth=0.85, zorder=3)
        axD.bar(i, q75 - q25, bottom=q25, width=0.42, facecolor="#FFFFFF", edgecolor=col, linewidth=1.05, zorder=4)
        axD.hlines(med, i - 0.21, i + 0.21, color=col, linewidth=1.6, zorder=5)

    add_significance_bracket(axD, 0, 3, 20.6, 0.8, r"$p < 10^{-4}$ (−69%)", color=NEUTRALS["ink"])
    add_significance_bracket(axD, 2, 3, 12.2, 0.7, r"$p < 10^{-3}$", color=SLATE)

    axD.set_xticks(positions)
    axD.set_xticklabels([g[0] for g in groups], fontsize=6.0)
    axD.set_ylim(1.5, 24.5)
    axD.set_ylabel("Edge localization RMSE (nm)")
    axD.text(3.35, 17.8, "$n = 24$ dies / group", fontsize=5.6, color=SLATE, ha="right")
    panel_label(axD, "D", venue="science", x=-0.15, y=1.05)

    return save_pub_figure(fig, out_base, dpi=600)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "out" / "showcase2_science_data_panels"
    files = build_science_data_figure(out)
    print("Generated Showcase 2:", files)
