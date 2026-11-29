#!/usr/bin/env python3
"""
Publication-Grade Scientific Data Figure Styling Engine (Zero-AI-Flavor Matplotlib).

Encodes journal-verified physical dimensions, typography, restrained empirically
grounded palettes, foreground/background visual hierarchy, direct labeling,
scale bars, slope triangles, Pareto frontiers, and Illustrator-editable vector export
for Nature, Science, IEEE TPAMI, ICLR, and IEEE Chip/Instrumentation venues.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import ConnectionPatch, Rectangle

MM_PER_INCH = 25.4

VENUE_WIDTHS_MM: dict[str, dict[str, float]] = {
    "nature": {"single": 89.0, "1.5col": 120.0, "double": 183.0},
    "science": {"single": 55.0, "1.5col": 120.0, "double": 184.0},
    "tpami": {"single": 88.9, "1.5col": 135.0, "double": 181.8},
    "iclr": {"single": 139.7, "1.5col": 139.7, "double": 139.7},
    "ieee_chip": {"single": 88.9, "1.5col": 135.0, "double": 181.8},
}

# Restrained, colorblind-aware, publication-calibrated palettes (NO tab10 / neon RGB / jet)
PALETTES: dict[str, list[str]] = {
    # Nature / Nature Electronics / Nature Photonics: crisp deep blue + vermilion + teal + ochre + plum + slate
    "nature_hw": [
        "#2B5B84",  # Hero Deep Steel Blue
        "#C84B31",  # Hero Warm Vermilion
        "#2A8C82",  # Muted Teal
        "#C98A2B",  # Warm Ochre / Gold
        "#6D597A",  # Muted Plum
        "#5C6B73",  # Cool Slate Gray
        "#7EA172",  # Desaturated Sage
    ],
    # Science / Science Advances: refined mineral tones
    "science_clean": [
        "#1F4E79",  # Deep Prussian Blue
        "#B83A2D",  # Mineral Crimson
        "#2F7D6D",  # Verdigris Teal
        "#C48B28",  # Antique Amber
        "#5B4B8A",  # Dusk Indigo
        "#64748B",  # Structural Slate
    ],
    # IEEE TPAMI / ICLR: modern restrained editorial palette
    "tpami_iclr": [
        "#255C99",  # Editorial Cobalt
        "#D1495B",  # Restrained Coral Red
        "#3E8989",  # Pine Teal
        "#D49A3A",  # Muted Mustard
        "#6B5B95",  # Soft Violet
        "#707B84",  # Neutral Graphite
    ],
    # Chip / Semiconductor / Instrumentation semantic role map
    "semiconductor_roles": [
        "#24527A",  # Measured / Proposed (Hero foreground)
        "#C24E2D",  # Thermal / Nonlinear / Highlight anomaly
        "#2A7F7D",  # Optical / Reference channel
        "#8D99AE",  # Baseline 1 (receded)
        "#B8C2CC",  # Baseline 2 / Theory (receded)
        "#B47B1B",  # Electrical / Bias / Power
    ],
}

# Neutral structural tokens
NEUTRALS = {
    "ink": "#111827",
    "axis": "#334155",
    "muted_text": "#475569",
    "baseline_dark": "#64748B",
    "baseline_light": "#94A3B8",
    "grid": "#E2E8F0",
    "panel_tint": "#F8FAFC",
}


def make_diverging_cmap(name: str = "pub_blue_vermilion") -> LinearSegmentedColormap:
    """Restrained perceptually balanced diverging colormap (no harsh pure-red/pure-blue)."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#1B4366", "#4E81A8", "#B7D0E1", "#F7F7F7", "#EAB9A8", "#C85A3B", "#7F2513"],
        N=256,
    )


def make_sequential_cmap(name: str = "pub_slate_teal_amber") -> LinearSegmentedColormap:
    """Clean perceptually ordered sequential colormap suitable for AFM/SEM/field heatmaps."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#132238", "#204A6E", "#2E7D82", "#7CB395", "#D7D28B", "#F6F1D5"],
        N=256,
    )


def apply_venue_style(venue: str = "nature", font_scale: float = 1.0) -> None:
    """Configure Matplotlib rcParams to strict top-journal publication standards."""
    v = venue.lower()
    use_serif = v == "tpami"
    base_pt = (6.8 if v in ("nature", "science") else 7.8) * font_scale
    tick_pt = (6.2 if v in ("nature", "science") else 7.0) * font_scale
    title_pt = (7.4 if v in ("nature", "science") else 8.2) * font_scale

    if use_serif:
        font_family = "serif"
        font_list = ["Times New Roman", "STIXGeneral", "DejaVu Serif"]
        math_set = "stix"
    else:
        font_family = "sans-serif"
        font_list = ["Helvetica", "Arial", "Helvetica Neue", "DejaVu Sans"]
        math_set = "stixsans"

    pal_key = "nature_hw" if v == "nature" else ("science_clean" if v == "science" else "tpami_iclr")

    mpl.rcParams.update({
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
        "savefig.edgecolor": "none",
        "savefig.dpi": 600,
        "figure.dpi": 200,
        # Editable TrueType / native SVG fonts for Adobe Illustrator
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        # Typography
        "font.family": font_family,
        f"font.{font_family}": font_list,
        "mathtext.fontset": math_set,
        "font.size": base_pt,
        "axes.titlesize": title_pt,
        "axes.titleweight": "bold",
        "axes.titlepad": 4.5,
        "axes.labelsize": base_pt,
        "axes.labelcolor": NEUTRALS["ink"],
        "axes.labelpad": 3.0,
        "xtick.labelsize": tick_pt,
        "ytick.labelsize": tick_pt,
        "xtick.color": NEUTRALS["axis"],
        "ytick.color": NEUTRALS["axis"],
        "text.color": NEUTRALS["ink"],
        "legend.fontsize": tick_pt,
        "legend.frameon": False,
        "legend.handlelength": 1.6,
        "legend.handletextpad": 0.45,
        "legend.columnspacing": 1.0,
        "legend.borderaxespad": 0.3,
        # Crisp hairline axes & ticks
        "axes.edgecolor": NEUTRALS["axis"],
        "axes.linewidth": 0.65,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "grid.color": NEUTRALS["grid"],
        "grid.linewidth": 0.45,
        "grid.linestyle": "--",
        "xtick.major.width": 0.60,
        "ytick.major.width": 0.60,
        "xtick.minor.width": 0.45,
        "ytick.minor.width": 0.45,
        "xtick.major.size": 2.8,
        "ytick.major.size": 2.8,
        "xtick.minor.size": 1.6,
        "ytick.minor.size": 1.6,
        "xtick.direction": "out",
        "ytick.direction": "out",
        # Clean lines & markers
        "lines.linewidth": 1.25,
        "lines.markersize": 3.6,
        "lines.markeredgewidth": 0.5,
        "patch.linewidth": 0.6,
        "axes.prop_cycle": mpl.cycler(color=PALETTES[pal_key]),
    })


def figure_for_venue(
    venue: str = "nature",
    cols: str = "double",
    height_mm: float = 105.0,
    constrained_layout: bool = False,
) -> plt.Figure:
    w_mm = VENUE_WIDTHS_MM.get(venue.lower(), VENUE_WIDTHS_MM["nature"]).get(cols, 183.0)
    return plt.figure(
        figsize=(w_mm / MM_PER_INCH, height_mm / MM_PER_INCH),
        constrained_layout=constrained_layout,
        facecolor="#FFFFFF",
    )


def box_axes(ax: plt.Axes, ticks_in: bool = True) -> None:
    """Enable clean 4-spine hairline frame with inward ticks (standard for physics/photonics/heatmaps)."""
    for sp in ("top", "right", "bottom", "left"):
        ax.spines[sp].set_visible(True)
        ax.spines[sp].set_linewidth(0.65)
        ax.spines[sp].set_color(NEUTRALS["axis"])
    if ticks_in:
        ax.tick_params(which="both", direction="in", top=True, right=True)


def subtle_ygrid(ax: plt.Axes) -> None:
    """Whisper-light horizontal guide lines (for bar/distribution/ablation charts only)."""
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=NEUTRALS["grid"], linestyle="-", linewidth=0.45, alpha=0.9)
    ax.xaxis.grid(False)


def panel_label(
    ax: plt.Axes,
    letter: str,
    venue: str = "nature",
    x: float = -0.14,
    y: float = 1.07,
    size_pt: float = 8.5,
) -> None:
    v = venue.lower()
    if v == "nature":
        txt = letter.lower()
    elif v == "science":
        txt = letter.upper()
    else:
        txt = f"({letter.lower()})"
    ax.text(
        x, y, txt,
        transform=ax.transAxes,
        fontsize=size_pt,
        fontweight="bold",
        color=NEUTRALS["ink"],
        va="bottom",
        ha="left",
    )


def direct_label(
    ax: plt.Axes,
    x: float,
    y: float,
    text: str,
    color: str,
    dx_pt: float = 4.0,
    dy_pt: float = 0.0,
    ha: str = "left",
    va: str = "center",
    bold: bool = False,
    size_pt: float | None = None,
) -> None:
    """Place direct inline label near a curve endpoint instead of a cluttered box legend."""
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(dx_pt, dy_pt),
        textcoords="offset points",
        color=color,
        fontsize=size_pt or (mpl.rcParams["xtick.labelsize"]),
        fontweight="bold" if bold else "normal",
        ha=ha,
        va=va,
    )


def plot_with_ci(
    ax: plt.Axes,
    x: Sequence[float],
    y_mean: Sequence[float],
    y_err: Sequence[float] | None,
    color: str,
    is_hero: bool = True,
    label: str | None = None,
    linestyle: str = "-",
    marker: str | None = None,
    markevery: int | None = None,
) -> None:
    """Foreground/background visual hierarchy: hero curves pop cleanly; baselines recede."""
    xa = np.asarray(x, dtype=float)
    ym = np.asarray(y_mean, dtype=float)
    lw = 1.45 if is_hero else 0.95
    alpha_line = 1.0 if is_hero else 0.80
    z = 4 if is_hero else 2
    if y_err is not None:
        ye = np.asarray(y_err, dtype=float)
        ax.fill_between(
            xa, ym - ye, ym + ye,
            color=color,
            alpha=0.16 if is_hero else 0.09,
            linewidth=0,
            zorder=z - 1,
        )
    ax.plot(
        xa, ym,
        color=color,
        linewidth=lw,
        linestyle=linestyle,
        alpha=alpha_line,
        marker=marker,
        markevery=markevery,
        markersize=3.4 if is_hero else 2.8,
        markerfacecolor="#FFFFFF" if marker and not is_hero else color,
        markeredgecolor=color,
        markeredgewidth=0.7,
        label=label,
        zorder=z,
    )


def add_scalebar(
    ax: plt.Axes,
    length_data: float,
    label: str,
    loc: str = "lower right",
    color: str = "#FFFFFF",
    pad_frac: float = 0.06,
    bar_height_frac: float = 0.025,
) -> None:
    """Publication-grade scale bar for SEM/TEM/AFM/optical maps."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    xr, yr = abs(x1 - x0), abs(y1 - y0)
    xmin, xmax = min(x0, x1), max(x0, x1)
    ymin, ymax = min(y0, y1), max(y0, y1)
    bh = yr * bar_height_frac

    if "right" in loc:
        bx = xmax - xr * pad_frac - length_data
    else:
        bx = xmin + xr * pad_frac
    if "lower" in loc:
        by = ymin + yr * pad_frac
        ty = by + bh + yr * 0.02
        va = "bottom"
    else:
        by = ymax - yr * pad_frac - bh
        ty = by - yr * 0.02
        va = "top"

    # Respect inverted y-axis (imshow default)
    if y0 > y1:
        if "lower" in loc:
            by = y0 - yr * pad_frac - bh
            ty = by - yr * 0.02
            va = "bottom"
        else:
            by = y1 + yr * pad_frac
            ty = by + bh + yr * 0.02
            va = "top"

    rect = Rectangle((bx, by), length_data, bh, facecolor=color, edgecolor="none", zorder=10)
    ax.add_patch(rect)
    ax.text(
        bx + length_data / 2.0, ty, label,
        color=color, fontsize=mpl.rcParams["xtick.labelsize"],
        fontweight="bold", ha="center", va=va, zorder=10,
    )


def add_slope_triangle(
    ax: plt.Axes,
    x0: float,
    x1: float,
    y0: float,
    slope: float,
    label: str,
    color: str = "#475569",
    above: bool = False,
) -> None:
    """Clean log-log scaling-law slope indicator triangle (e.g., ∝ f^{-1}, -20 dB/dec)."""
    y1 = y0 * ((x1 / x0) ** slope)
    if above:
        corner_x, corner_y = x0, y1
        tx, ty, ha, va = (x0 * x1) ** 0.5, y1 * 1.12, "center", "bottom"
    else:
        corner_x, corner_y = x1, y0
        tx, ty, ha, va = x1 * 1.08, (y0 * y1) ** 0.5, "left", "center"
    ax.plot([x0, corner_x, x1, x0], [y0, corner_y, y1, y0], color=color, linewidth=0.65, zorder=5)
    ax.text(tx, ty, label, color=color, fontsize=mpl.rcParams["xtick.labelsize"] * 0.92, ha=ha, va=va)


def add_significance_bracket(
    ax: plt.Axes,
    x1: float,
    x2: float,
    y: float,
    h: float,
    text: str,
    color: str = "#334155",
) -> None:
    """Crisp hairline statistical significance bracket."""
    ax.plot([x1, x1, x2, x2], [y, y + h, y + h, y], color=color, linewidth=0.65, clip_on=False)
    ax.text((x1 + x2) / 2.0, y + h * 1.15, text, ha="center", va="bottom", color=color, fontsize=mpl.rcParams["xtick.labelsize"] * 0.92)


def draw_pareto_frontier(
    ax: plt.Axes,
    xs: Sequence[float],
    ys: Sequence[float],
    maximize_x: bool = False,
    maximize_y: bool = True,
    color: str = "#2B5B84",
) -> list[int]:
    """Compute and draw a crisp dashed Pareto frontier across benchmark points."""
    pts = list(enumerate(zip(xs, ys)))
    pts.sort(key=lambda t: (-t[1][0] if maximize_x else t[1][0]))
    frontier_idx: list[int] = []
    best_y = -float("inf") if maximize_y else float("inf")
    for idx, (x, y) in pts:
        if (maximize_y and y >= best_y) or (not maximize_y and y <= best_y):
            frontier_idx.append(idx)
            best_y = y
    fx = [xs[i] for i in frontier_idx]
    fy = [ys[i] for i in frontier_idx]
    ax.plot(fx, fy, color=color, linestyle="--", linewidth=0.9, alpha=0.75, zorder=2)
    return frontier_idx


def monochrome_ramp(n: int = 5, family: str = "blue") -> list[str]:
    """Single-hue luminance ramp for parametric sweeps (replaces cluttered multi-row legends)."""
    ramps = {
        "blue": ["#A8C6DF", "#76A3C8", "#467EAE", "#275A86", "#133654"],
        "teal": ["#AED4D1", "#78B5B0", "#45918C", "#256965", "#134240"],
        "crimson": ["#EAB3A8", "#DA8070", "#C5513E", "#9C3121", "#6B1B10"],
        "slate": ["#CBD5E1", "#94A3B8", "#64748B", "#475569", "#1E293B"],
    }
    base = ramps.get(family, ramps["blue"])
    if n == len(base):
        return base
    cmap = LinearSegmentedColormap.from_list("ramp", base, N=max(2, n))
    return [mpl.colors.to_hex(cmap(i / max(1, n - 1))) for i in range(n)]


def add_sweep_arrow(
    ax: plt.Axes,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    label: str,
    color: str = "#334155",
    label_offset_pt: tuple[float, float] = (4.0, 0.0),
) -> None:
    """Nature Electronics parametric sweep indicator arrow (replaces 6-entry bias legends)."""
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=0.75, mutation_scale=7.5),
        zorder=6,
    )
    ax.annotate(
        label,
        xy=((x0 + x1) / 2.0, (y0 + y1) / 2.0),
        xytext=label_offset_pt,
        textcoords="offset points",
        fontsize=mpl.rcParams["xtick.labelsize"] * 0.95,
        color=color,
        va="center",
        ha="left",
        zorder=6,
    )


def plot_measured_and_fit(
    ax: plt.Axes,
    x_meas: Sequence[float],
    y_meas: Sequence[float],
    x_fit: Sequence[float],
    y_fit: Sequence[float],
    color: str,
    marker: str = "o",
    label: str | None = None,
    y_err: Sequence[float] | None = None,
) -> None:
    """Nature Photonics idiom: hollow unfilled markers for measured scatter + crisp solid line for theory/fit."""
    if y_err is not None:
        ax.errorbar(
            x_meas, y_meas, yerr=y_err, fmt=marker,
            color=color, markerfacecolor="#FFFFFF", markeredgecolor=color,
            markeredgewidth=0.7, markersize=3.2, elinewidth=0.6, capsize=1.5,
            linestyle="none", zorder=3,
        )
    else:
        ax.scatter(
            x_meas, y_meas, s=11.0, facecolors="#FFFFFF", edgecolors=color,
            linewidths=0.7, marker=marker, zorder=3,
        )
    ax.plot(x_fit, y_fit, color=color, linewidth=1.35, label=label, zorder=4)


def dual_y_axes(
    ax: plt.Axes,
    left_color: str,
    right_color: str,
    left_label: str,
    right_label: str,
) -> plt.Axes:
    """Color-matched dual-y axes (Nature Electronics transfer/Bode convention) with crisp inward ticks."""
    ax2 = ax.twinx()
    ax.spines["top"].set_visible(True)
    ax.spines["top"].set_linewidth(0.65)
    ax.spines["top"].set_color(NEUTRALS["axis"])
    ax.spines["right"].set_visible(False)
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_visible(True)
    ax.spines["left"].set_color(left_color)
    ax2.spines["right"].set_color(right_color)
    ax.spines["left"].set_linewidth(0.75)
    ax2.spines["right"].set_linewidth(0.75)
    ax.tick_params(axis="y", colors=left_color, direction="in")
    ax2.tick_params(axis="y", colors=right_color, direction="in")
    ax.tick_params(axis="x", direction="in", top=True)
    ax.set_ylabel(left_label, color=left_color)
    ax2.set_ylabel(right_label, color=right_color)
    return ax2


def add_horizon_ladder(
    ax: plt.Axes,
    levels: Sequence[tuple[float, str, str, str, bool]],
    x_label_frac: float = 0.98,
    right_pad_frac: float = 0.02,
    band: tuple[float, float, str] | None = None,
) -> None:
    """Science/Nature right-margin aligned horizontal reference ladder (e.g., upper bounds & consensus).

    `levels`: list of `(y_val, inline_desc, right_num_str, color, is_bold)` tuples.
    `band`: optional `(y_lo, y_hi, hatch_label)` shaded uncertainty band with diagonal hatch.
    """
    if band is not None:
        y_lo, y_hi, b_lbl = band
        ax.axhspan(y_lo, y_hi, facecolor="#E2E8F0", edgecolor="#94A3B8", hatch="////", lw=0.35, alpha=0.55, zorder=0, label=b_lbl)

    trans = ax.get_yaxis_transform()  # x in axes-fraction [0..1], y in data units
    fs = mpl.rcParams["xtick.labelsize"] * 0.88
    for y_val, desc, rnum, col, is_bold in levels:
        lw = 0.95 if is_bold else 0.65
        ls = "-" if is_bold else "--"
        ax.axhline(y_val, color=col, lw=lw, ls=ls, zorder=2)
        if desc:
            ax.text(
                x_label_frac, y_val, desc,
                transform=trans, ha="right", va="bottom",
                fontsize=fs, fontweight="bold" if is_bold else "normal",
                color=col, zorder=5,
                bbox=dict(boxstyle="square,pad=0.08", facecolor="#FFFFFF", edgecolor="none", alpha=0.82),
            )
        if rnum:
            ax.text(
                1.0 + right_pad_frac, y_val, rnum,
                transform=trans, ha="left", va="center",
                fontsize=fs, fontweight="bold" if is_bold else "normal",
                color=col, clip_on=False, zorder=5,
            )


def add_target_crosshair(
    ax: plt.Axes,
    x: float,
    y: float,
    label: str = "",
    color: str = "#C24E2D",
    marker_size: float = 32.0,
) -> None:
    """Pin an operating/baseline target point (x*, y*) to both axes with crisp dotted crosshairs."""
    ax.axvline(x, color=color, ls=":", lw=0.85, zorder=2)
    ax.axhline(y, color=color, ls=":", lw=0.85, zorder=2)
    ax.scatter([x], [y], s=marker_size, color=color, edgecolors="#FFFFFF", linewidths=0.7, zorder=6)
    if label:
        ax.annotate(
            label,
            xy=(x, y),
            xytext=(6.0, -8.0),
            textcoords="offset points",
            fontsize=mpl.rcParams["xtick.labelsize"] * 0.92,
            fontweight="bold",
            color=color,
            ha="left",
            va="top",
            zorder=7,
        )


def plot_regime_bands(
    ax: plt.Axes,
    regimes: Sequence[tuple[float, float, str, str]],
    axis: str = "y",
    alpha: float = 0.22,
) -> None:
    """Draw physical regime shading bands along y or x (e.g., Alfvén / Tearing / Shot-noise regimes)."""
    fs = mpl.rcParams["xtick.labelsize"] * 0.88
    for lo, hi, lbl, col in regimes:
        if axis == "y":
            ax.axhspan(lo, hi, color=col, alpha=alpha, lw=0, zorder=0)
            ym = (lo * hi) ** 0.5 if ax.get_yscale() == "log" else 0.5 * (lo + hi)
            ax.text(0.97, ym, lbl, transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=fs, fontweight="bold", color=col, zorder=3)
        else:
            ax.axvspan(lo, hi, color=col, alpha=alpha, lw=0, zorder=0)
            xm = (lo * hi) ** 0.5 if ax.get_xscale() == "log" else 0.5 * (lo + hi)
            ax.text(xm, 0.95, lbl, transform=ax.get_xaxis_transform(), ha="center", va="top",
                    fontsize=fs, fontweight="bold", color=col, zorder=3)


def plot_unsmoothed_map(
    ax: plt.Axes,
    data: np.ndarray,
    cmap: str | mpl.colors.Colormap = "pub_seq",
    diverging_zero: bool = False,
    extent: Sequence[float] | None = None,
    origin: str = "lower",
) -> mpl.image.AxesImage:
    """Render raw experimental 2D scan data with ZERO artificial bicubic smoothing (Science/IEEE rule)."""
    from matplotlib.colors import TwoSlopeNorm

    cm = make_sequential_cmap() if cmap == "pub_seq" else (make_diverging_cmap() if cmap == "pub_div" else cmap)
    norm = None
    if diverging_zero:
        mval = float(np.nanmax(np.abs(data))) or 1.0
        norm = TwoSlopeNorm(vmin=-mval, vcenter=0.0, vmax=mval)
    im = ax.imshow(data, cmap=cm, norm=norm, interpolation="nearest", aspect="auto", extent=extent, origin=origin)
    box_axes(ax, ticks_in=True)
    return im


def plot_rl_trajectory_with_milestone(
    ax: plt.Axes,
    steps: Sequence[float],
    mean: Sequence[float],
    std: Sequence[float] | None = None,
    color: str = "#2B5B84",
    label: str | None = None,
    milestone_band: tuple[float, float] | None = None,
    milestone_text: str | None = None,
) -> None:
    """Plot a training/RL trajectory with confidence envelope and optional emergence milestone band (Nature R1-Zero idiom)."""
    xs = np.asarray(steps, dtype=float)
    ys = np.asarray(mean, dtype=float)
    if std is not None:
        sd = np.asarray(std, dtype=float)
        ax.fill_between(xs, ys - sd, ys + sd, color=color, alpha=0.16, linewidth=0)
    ax.plot(xs, ys, color=color, linewidth=1.7, label=label)
    if milestone_band is not None:
        x0, x1 = milestone_band
        ax.axvspan(x0, x1, color="#F5E7CC", alpha=0.42, zorder=0)
        if milestone_text:
            xm = 0.5 * (x0 + x1)
            ym = float(ys[int(np.argmin(np.abs(xs - xm)))])
            ax.annotate(
                milestone_text,
                xy=(xm, ym),
                xytext=(x1 + 0.04 * (xs[-1] - xs[0]), ym * 0.72),
                fontsize=6.5, fontweight="bold", color="#7A4F0E",
                bbox={"boxstyle": "round,pad=0.28", "facecolor": "#FFFDF7", "edgecolor": "#C98A2B", "lw": 0.7},
                arrowprops={"arrowstyle": "->", "color": "#7A4F0E", "lw": 0.85},
            )


def save_pub_figure(fig: plt.Figure, out_base: str | Path, dpi: int = 600, pad_inches: float = 0.03) -> dict[str, str]:
    """Export publication-ready .pdf, .svg, and high-DPI .png simultaneously."""
    base = Path(out_base)
    base.parent.mkdir(parents=True, exist_ok=True)
    pdf_p = base.with_suffix(".pdf")
    svg_p = base.with_suffix(".svg")
    png_p = base.with_suffix(".png")
    fig.savefig(pdf_p, bbox_inches="tight", pad_inches=pad_inches)
    fig.savefig(svg_p, bbox_inches="tight", pad_inches=pad_inches)
    fig.savefig(png_p, dpi=dpi, bbox_inches="tight", pad_inches=pad_inches)
    return {"pdf": str(pdf_p), "svg": str(svg_p), "png": str(png_p)}
