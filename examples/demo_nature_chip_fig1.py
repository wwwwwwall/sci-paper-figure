#!/usr/bin/env python3
"""
Showcase 1: Nature Electronics Double-Column Hero Fig. 1 (183 x 118 mm).

Demonstrates a zero-AI-flavor multi-panel hardware/chip/instrumentation Fig. 1:
  a) Orthographic 2.5D trench metrology wafer + AFM thermal probe + flush-right elbow callouts
  b) 180 nm CMOS dual-channel readout ASIC floorplan + IEEE analog front-end signal chain
  c) Embedded 600 DPI dual-y measured topography vs thermovoltage scan profile
  d) Embedded 600 DPI noise-vs-power FoM Pareto frontier against prior literature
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
    PALETTES,
    apply_venue_style,
    box_axes,
    direct_label,
    draw_pareto_frontier,
    dual_y_axes,
    plot_measured_and_fit,
)
from svg_fig1_composer import SciFigCanvas  # noqa: E402

HERO_BLUE = "#2B5B84"
HERO_RED = "#C84B31"
HERO_TEAL = "#2A8C82"
SLATE_DARK = "#334155"
SLATE_MID = "#64748B"


def render_subpanel_c(out_png: Path) -> None:
    """Panel c: Dual-y measured topography z(x) vs thermovoltage ΔV_th(x) across a 120 nm trench."""
    apply_venue_style("nature", font_scale=1.02)
    rng = np.random.default_rng(7)
    x_fit = np.linspace(-260, 260, 320)
    # Trench geometry centered at 0, width 120 nm, depth 45 nm
    edge_l = 0.5 * (1.0 + np.tanh((x_fit + 60.0) / 9.5))
    edge_r = 0.5 * (1.0 + np.tanh((x_fit - 60.0) / 9.5))
    z_fit = -45.0 * (edge_l - edge_r)

    # Thermovoltage signal exhibits slight spatial thermal lag (+18 nm) and asymmetric edge peak
    lag = 18.0
    v_fit = (
        6.2
        + 14.8 * (0.5 * (1.0 + np.tanh((x_fit - lag + 60.0) / 14.0)) - 0.5 * (1.0 + np.tanh((x_fit - lag - 60.0) / 14.0)))
        + 3.1 * np.exp(-((x_fit - (60.0 + lag)) / 24.0) ** 2)
    )

    idx_m = np.linspace(6, len(x_fit) - 7, 34, dtype=int)
    x_m = x_fit[idx_m]
    z_m = z_fit[idx_m] + rng.normal(0, 1.3, size=len(idx_m))
    v_m = v_fit[idx_m] + rng.normal(0, 0.48, size=len(idx_m))

    fig, ax = plt.subplots(figsize=(86.0 / 25.4, 48.0 / 25.4), facecolor="#FFFFFF")
    ax2 = dual_y_axes(
        ax,
        left_color=HERO_BLUE,
        right_color=HERO_RED,
        left_label="Topography $z$ (nm)",
        right_label=r"Thermovoltage $\Delta V_{\mathrm{th}}$ ($\mu$V)",
    )

    # Subtle shaded physical trench zone
    ax.axvspan(-60, 60, color="#F1F5F9", zorder=0)
    ax.axvline(60.0, color=HERO_BLUE, linestyle=":", linewidth=0.65, alpha=0.8)
    ax.axvline(60.0 + lag, color=HERO_RED, linestyle=":", linewidth=0.65, alpha=0.8)

    plot_measured_and_fit(ax, x_m, z_m, x_fit, z_fit, color=HERO_BLUE, marker="o")
    plot_measured_and_fit(ax2, x_m, v_m, x_fit, v_fit, color=HERO_RED, marker="s")

    ax.set_xlim(-250, 250)
    ax.set_ylim(-58, 16)
    ax2.set_ylim(2, 29)
    ax.set_xlabel(r"Lateral scan position $x$ (nm)")

    # Crisp inline annotations (ZERO redundant legend box, ZERO top plot title!)
    ax.text(-235, 10.5, "Trench: 120 nm", fontsize=6.0, color=SLATE_MID)
    ax.annotate(
        r"$\Delta x = 18\,\mathrm{nm}$",
        xy=(72, 10.0),
        xytext=(128, 10.0),
        fontsize=5.8,
        color=HERO_RED,
        fontweight="bold",
        arrowprops=dict(arrowstyle="-|>", color=HERO_RED, lw=0.6, mutation_scale=6),
        va="center",
    )
    direct_label(ax, -165, 5.2, r"$z(x)$", HERO_BLUE, dx_pt=0, dy_pt=0, bold=True, size_pt=6.3)
    direct_label(ax2, -165, 9.8, r"$\Delta V_{\mathrm{th}}(x)$", HERO_RED, dx_pt=0, dy_pt=0, bold=True, size_pt=6.3)

    fig.tight_layout(pad=0.35)
    fig.savefig(out_png, dpi=600, facecolor="#FFFFFF")
    plt.close(fig)


def render_subpanel_d(out_png: Path) -> None:
    """Panel d: Noise-vs-power Figure-of-Merit Pareto frontier vs state of the art."""
    from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter

    apply_venue_style("nature", font_scale=1.02)
    fig, ax = plt.subplots(figsize=(85.0 / 25.4, 48.0 / 25.4), facecolor="#FFFFFF")
    box_axes(ax, ticks_in=True)

    # Prior works: (power_mW, noise_nV_rtHz, label, dx, dy)
    priors = [
        (64.0, 1.38, "Benchtop Cryo", -2, 7),
        (36.0, 2.6, "ISSCC '21", 4, 2),
        (19.5, 4.3, "JSSC '22", 4, 1),
        (11.2, 6.8, "Nat. Electron. '23", 5, 0),
        (48.0, 5.4, "TIM '23", 4, 1),
        (2.5, 9.8, "RSI '24", 5, 1),
        (24.0, 9.2, "VLSI '24", 4, 0),
    ]
    this_p, this_n = 4.2, 1.85

    # Subtle iso-FoM diagonal lines (Power * Noise^2 = const)
    px = np.logspace(0.2, 2.0, 80)
    for fom_val in [14.0, 140.0, 1400.0]:
        py = np.sqrt(fom_val / px)
        ax.plot(px, py, color="#E2E8F0", linestyle="-", linewidth=0.55, zorder=0)

    xs_all = [p[0] for p in priors] + [this_p]
    ys_all = [p[1] for p in priors] + [this_n]
    draw_pareto_frontier(ax, xs_all, ys_all, maximize_x=False, maximize_y=False, color=HERO_BLUE)

    # Plot receded baselines
    for pw, ns, lbl, dx, dy in priors:
        ax.scatter([pw], [ns], s=20, facecolors="#FFFFFF", edgecolors=SLATE_MID, linewidths=0.85, zorder=3)
        ax.annotate(
            lbl, xy=(pw, ns), xytext=(dx, dy), textcoords="offset points",
            fontsize=5.5, color=SLATE_MID, ha="left" if dx >= 0 else "right", va="center",
        )

    # Hero marker: This work
    ax.scatter([this_p], [this_n], s=58, marker="*", facecolors=HERO_RED, edgecolors="#7F2513", linewidths=0.5, zorder=5)
    ax.annotate(
        "This work\n(1.85 nV/√Hz, 4.2 mW)",
        xy=(this_p, this_n),
        xytext=(6, 4),
        textcoords="offset points",
        fontsize=5.7,
        fontweight="bold",
        color=HERO_RED,
        ha="left",
        va="bottom",
    )

    # Subtle "Better" arrow in lower-left corner
    ax.annotate(
        "", xy=(2.15, 1.18), xytext=(3.6, 2.15),
        arrowprops=dict(arrowstyle="-|>", color=HERO_BLUE, lw=0.75, mutation_scale=7),
    )
    ax.text(2.1, 2.35, "Better", fontsize=5.6, fontweight="bold", color=HERO_BLUE, ha="left")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1.8, 95.0)
    ax.set_ylim(1.0, 16.0)
    # Clean non-overlapping numeric log ticks (no colliding 2x10^0 / 3x10^0 minor labels!)
    ax.xaxis.set_major_locator(FixedLocator([2, 5, 10, 20, 50]))
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_major_locator(FixedLocator([1, 2, 5, 10]))
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("ASIC readout power (mW)")
    ax.set_ylabel(r"Input noise ($\mathrm{nV\,Hz^{-1/2}}$)")

    fig.tight_layout(pad=0.35)
    fig.savefig(out_png, dpi=600, facecolor="#FFFFFF")
    plt.close(fig)


def build_fig1(out_base: Path) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as td:
        png_c = Path(td) / "panel_c.png"
        png_d = Path(td) / "panel_d.png"
        render_subpanel_c(png_c)
        render_subpanel_d(png_d)

        c = SciFigCanvas.for_venue("nature", cols="double", height_mm=116.0)

        # ================== PANEL a: Top-left (Physical Probe + Isometric Wafer Trench) ==================
        c.panel_label("a", 2.5, 6.0)
        c.panel_subtitle(7.2, 5.8, "In-situ thermovoltage nanometrology probe", size_pt=6.8)

        # Orthographic wafer stack (Si substrate -> SiO2 dielectric -> Si patterned layer with central trench)
        # Draw clean flat 2D+2.5D technical cross-section (high legibility, zero cartoonish perspective)
        wx, wy, ww = 10.0, 44.0, 56.0
        # Si substrate (bottom)
        c.raw(
            f'<rect x="{wx:.2f}" y="{wy+10.5:.2f}" width="{ww:.2f}" height="8.5" '
            f'fill="url(#hatch_si)" stroke="{SLATE_DARK}" stroke-width="0.28"/>'
        )
        # SiO2 insulating layer
        c.raw(
            f'<rect x="{wx:.2f}" y="{wy+6.5:.2f}" width="{ww:.2f}" height="4.0" '
            f'fill="url(#hatch_oxide)" stroke="{SLATE_DARK}" stroke-width="0.26"/>'
        )
        # Top Si active film with precision etched 120 nm central trench
        tx0, tx1, td_depth = wx + 21.5, wx + 34.5, 5.2
        c.raw(
            f'<path d="M {wx:.2f} {wy+6.5:.2f} V {wy:.2f} H {tx0:.2f} V {wy+td_depth:.2f} '
            f'H {tx1:.2f} V {wy:.2f} H {wx+ww:.2f} V {wy+6.5:.2f} Z" '
            f'fill="#E2E8F0" stroke="{SLATE_DARK}" stroke-width="0.30" stroke-linejoin="miter"/>'
        )
        # Subtle warm localized thermal hotspot zone right under probe tip
        c.add_def(
            '<radialGradient id="thermal_spot" cx="50%" cy="15%" r="70%">'
            '<stop offset="0%" stop-color="#C84B31" stop-opacity="0.45"/>'
            '<stop offset="65%" stop-color="#E8A88C" stop-opacity="0.16"/>'
            '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>'
            "</radialGradient>"
        )
        tip_x, tip_y = tx0 + 2.6, wy + td_depth - 0.1
        c.raw(f'<ellipse cx="{tip_x:.2f}" cy="{tip_y+1.2:.2f}" rx="5.5" ry="2.8" fill="url(#thermal_spot)"/>')

        # Dimension bar cleanly inside SiO2 band with crisp CAD text cutout
        c.dimension_bar(tx0, wy + 8.5, tx1, wy + 8.5, "", color=SLATE_DARK, tick_mm=0.9)
        c.wire_break_label((tx0 + tx1) / 2, wy + 8.5, "120 nm", color=SLATE_DARK, size_pt=5.1, bg="#EFF5FA", pad_x=0.9, pad_y=0.45, italic=False)

        # AFM Thermal Cantilever & Pyramidal Pt-Cr Probe Tip
        c.raw(
            # Cantilever holder block
            f'<rect x="10.0" y="21.0" width="12.0" height="7.5" rx="0.6" fill="#CBD5E1" stroke="{SLATE_DARK}" stroke-width="0.28"/>'
            # Cantilever beam angled slightly toward trench
            f'<polygon points="22.0,24.2 38.2,29.6 38.2,31.4 22.0,26.8" fill="#E3BE86" stroke="#734C0D" stroke-width="0.26"/>'
            # Pyramidal thermal tip dipping cleanly to tip_x, tip_y
            f'<polygon points="31.5,29.2 36.8,31.0 {tip_x:.2f},{tip_y:.2f}" fill="#C84B31" fill-opacity="0.22" stroke="{HERO_RED}" stroke-width="0.32" stroke-linejoin="round"/>'
        )
        c.text(16.0, 25.5, "Piezo", size_pt=5.4, weight="600", color="#0F172A", anchor="middle")

        # Optical beam deflection readout (Laser -> Cantilever top -> 4-quadrant PD)
        c.module_box(22.0, 9.5, 13.5, 6.2, "Laser", "670 nm", tone="teal", rx=0.7, title_pt=5.5, sub_pt=4.8, stroke_mm=0.26)
        c.optical_element("pd", 56.0, 12.6, size=6.0, angle=0.0, label="4-Q PD")
        # Incident & reflected translucent optical beams (soft thin solid crimson-teal rays)
        c.wire([(28.8, 15.7), (34.4, 28.4)], color=HERO_TEAL, width_mm=0.32, arrow_end=True, corner_r=0.0)
        c.wire([(34.4, 28.4), (52.5, 12.6)], color=HERO_TEAL, width_mm=0.32, arrow_end=True, corner_r=0.0)
        c.text(44.5, 22.4, "Optical lever", size_pt=5.2, color=HERO_TEAL, anchor="middle", rotate=-36.0)

        # Architectural Flush-Right Elbow Callouts (clear of ΔV_th wire at y=30.2!)
        align_x = 71.5
        c.elbow_callout(36.0, 36.8, align_x, 37.5, "Heated Pt–Cr tip", color=HERO_RED, size_pt=5.5)
        c.elbow_callout(64.0, 47.0, align_x, 45.2, "Etched Si film", color=SLATE_DARK, size_pt=5.5)
        c.elbow_callout(64.0, 52.5, align_x, 51.8, "Thermal SiO_{2}", color=HERO_BLUE, size_pt=5.5)
        c.elbow_callout(64.0, 58.5, align_x, 58.2, "p-Si substrate", color=SLATE_MID, size_pt=5.5)

        # ================== CROSS-GUTTER CONDUITS (a -> b) ==================
        # Channel 1: Optical Deflection z(x, y) -> ASIC
        c.wire([(59.0, 12.6), (99.0, 12.6), (99.0, 17.5)], color=HERO_BLUE, width_mm=0.38, arrow_end=True, corner_r=1.0)
        c.wire_break_label(79.5, 12.6, "z(x, y)", color=HERO_BLUE, size_pt=5.6)

        # Channel 2: Thermovoltage ΔV_th from tip -> ASIC
        c.wire([(36.8, 30.2), (89.5, 30.2), (89.5, 25.0), (96.0, 25.0)], color=HERO_RED, width_mm=0.38, arrow_end=True, corner_r=1.0)
        c.wire_break_label(78.5, 30.2, "ΔV_{th}(x, y)", color=HERO_RED, size_pt=5.6)

        # ================== PANEL b: Top-right (180 nm CMOS ASIC Floorplan + AFE Chain) ==================
        c.panel_label("b", 97.0, 6.0)
        c.panel_subtitle(101.8, 5.8, "180 nm CMOS lock-in readout ASIC", size_pt=6.8)

        # Clean ASIC Die Package with 1:1 color-locked internal blocks
        c.die_package(
            100.0, 10.5, 37.5, 27.5,
            pins_per_side=6,
            title="ASIC Die (2.1 × 1.8 mm^{2})",
            subblocks=[
                (0.02, 0.04, 0.45, 0.44, "Chopper\nLNA", "vermilion"),
                (0.51, 0.04, 0.47, 0.44, "Lock-in\nDemod", "blue"),
                (0.02, 0.54, 0.36, 0.42, "16-b ΣΔ\nADC", "teal"),
                (0.42, 0.54, 0.56, 0.42, "PID Piezo &\nLag Comp.", "amber"),
            ],
        )

        # Right-side Analog Front-End + Digital Signal Chain (exact IEEE schematic blocks!)
        c.group_zone(142.0, 10.0, 38.5, 51.5, label="Dual-channel AFE & DSP", fill="#F8FAFC", stroke="#94A3B8", dashed=True, rx=1.4)
        c.circuit_block("lna", 150.5, 20.5, size=7.2, label="LNA", tone="vermilion")
        c.circuit_block("mixer", 163.5, 20.5, size=6.0, label="f_{mod}", tone="blue")
        c.circuit_block("filter", 174.5, 20.5, size=6.2, label="", tone="blue")
        c.text(174.5, 16.8, "LPF", size_pt=5.2, weight="500", color=SLATE_DARK, anchor="middle")
        c.wire([(139.2, 20.5), (146.5, 20.5)], color=HERO_RED, width_mm=0.34, arrow_end=True)
        c.wire([(154.2, 20.5), (160.2, 20.5)], color=SLATE_DARK, width_mm=0.30, arrow_end=True)
        c.wire([(166.7, 20.5), (171.0, 20.5)], color=SLATE_DARK, width_mm=0.30, arrow_end=True)

        # Down to ADC -> Digital Lag Compensator
        c.circuit_block("adc", 173.5, 35.5, size=7.2, label="ADC", tone="teal")
        c.wire([(174.5, 23.2), (174.5, 31.8)], color=SLATE_DARK, width_mm=0.30, arrow_end=True)
        c.module_box(144.2, 31.6, 19.6, 7.8, "Lag Filter", "FIR · 16 b", tone="amber", rx=0.8, title_pt=5.5, sub_pt=4.8, stroke_mm=0.26)
        c.wire([(169.3, 35.5), (164.1, 35.5)], color=SLATE_DARK, width_mm=0.32, arrow_end=True)
        c.raw(f'<line x1="165.8" y1="36.6" x2="167.4" y2="34.4" stroke="{SLATE_DARK}" stroke-width="0.28"/>')
        c.text(166.6, 33.4, "16 b", size_pt=5.0, weight="500", color=SLATE_DARK, anchor="middle")

        # Embedded real mini-waveform inside DSP container showing phase-aligned output
        ts = np.linspace(0, 1, 60)
        w1 = np.where((ts > 0.30) & (ts < 0.70), 0.85, 0.12)
        w2 = 0.12 + 0.72 * (0.5 * (1 + np.tanh((ts - 0.34) / 0.04)) - 0.5 * (1 + np.tanh((ts - 0.74) / 0.04)))
        c.mini_waveform(145.8, 44.5, 31.0, 11.8, ts, w1, color=HERO_BLUE, fill_under=True, axis_label="Synchronized output", y2=w2, color2=HERO_RED)
        c.wire([(155.8, 39.4), (155.8, 44.2)], color=SLATE_DARK, width_mm=0.28, arrow_end=True)

        # Closed-loop PID piezo feedback arrow returning cleanly along lower track of top tier
        c.module_box(100.0, 44.0, 37.5, 11.5, "Closed-Loop Piezo Driver", "z-lock BW = 42 kHz · RMS < 12 pm", tone="neutral", rx=0.8, title_pt=5.6, sub_pt=4.9, stroke_mm=0.26)
        c.wire([(118.7, 39.6), (118.7, 43.8)], color=HERO_BLUE, width_mm=0.32, arrow_end=True)
        c.wire([(100.0, 49.8), (89.5, 49.8), (89.5, 62.6), (16.0, 62.6), (16.0, 28.9)], color=SLATE_MID, width_mm=0.28, dashed=True, arrow_end=True, corner_r=1.0)
        c.wire_break_label(52.0, 62.6, "Closed-loop z feedback", color=SLATE_MID, size_pt=5.2, italic=False)

        # Subtle full-width structural divider rule separating Hardware Tier (top) from Quantitative Proof Tier (bottom)
        c.raw(f'<line x1="3.0" y1="66.2" x2="180.0" y2="66.2" stroke="#E2E8F0" stroke-width="0.28"/>')

        # ================== PANEL c & d: Bottom Quantitative Proof Tier ==================
        c.panel_label("c", 2.5, 71.2)
        c.embed_png(4.5, 68.0, 86.0, 47.0, png_c)

        c.panel_label("d", 94.0, 71.2)
        c.embed_png(96.0, 68.0, 85.0, 47.0, png_d)

        return c.render(out_base, dpi=300)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "out" / "showcase1_nature_chip_fig1"
    files = build_fig1(out)
    print("Generated Showcase 1:", files)
