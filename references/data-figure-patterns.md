# Publication-Grade Scientific Data Figure Patterns

Distilled from **`1,205` real data figures** and **60 full-resolution VLM critiques** across *Nature*, *Nature Electronics*, *Nature Photonics*, *Nature Nanotechnology*, *Microsystems & Nanoengineering*, *Science*, *Science Advances*, *IEEE TPAMI*, *ICLR*, and *IEEE Chip/Instrumentation*.

---

## Core Design Equation for Data Figures

$$\text{Publication Authority} = \text{Exact Physical Width} + \text{Visual Hierarchy (Hero vs Receded)} + \text{Direct Annotation} + \text{Zero Chartjunk}$$

---

## The 12 Essential Engineering & Scientific Chart Idioms

### 1. Measured Scatter + Analytical Model Overlay
- Plot discrete experimental data as **hollow unfilled markers** (`markerfacecolor='#FFFFFF'`, `markeredgewidth=0.7`) or semi-transparent dots so overlapping density stays readable; draw theoretical/analytical fits as crisp `1.2–1.5 pt` solid or dashed lines on top.
- Put compact fit parameters directly inside an empty plot quadrant (`R² = 0.996`, `E_a = 0.42 eV`, `n = 15 devices`) — NEVER in a giant title above the axes.

### 2. Parametric Bias / Temperature Sweep (Zero Legend Clutter!)
- When plotting 4–8 curves swept over a continuous physical variable (`V_GS`, `V_DS`, `T`, `P_opt`, frequency):
  - **DO NOT** create a 6-row legend box.
  - Assign a single ordered **monochrome luminance ramp** (e.g., `#A5C7E2 → #122A44` or `#AED4D1 → #133838`) and draw ONE crisp thin directional arrow across the curve family labeled at start & end (`V_GS: 0 → 5 V` or `T = 4–300 K`).

### 3. Hero-vs-Baseline Foreground/Background Hierarchy
- On benchmark, ablation, or noise-floor plots comparing your method against 3–6 prior works:
  - **Proposed / Measured (Hero)**: Deep steel blue (`#2B5B84`) or mineral vermilion (`#C84B31`), `1.45–1.6 pt` solid line, filled markers, `zorder=5`, bold direct endpoint label.
  - **Baselines / Theory**: Cool slate grays (`#64748B`, `#94A3B8`, `#CBD5E1`) or muted secondary tones, `0.9–1.0 pt` dashed/dotted lines, hollow markers, `zorder=2`.

### 4. Figure-of-Merit (FoM) Pareto Frontier (`Nature Electronics` / `ISSCC` / `ICLR`)
- Plot competing works as muted gray/hollow markers labeled directly with `[ref]` or short author-year tags; plot **This work** as a distinct filled star/diamond in hero vermilion (`#C84B31`) or deep blue (`#2B5B84`).
- Draw a crisp dashed Pareto frontier (`draw_pareto_frontier()`), optional iso-FoM diagonal dashed guide lines (`FoM = 100 fJ/conv`), and a subtle corner arrow indicating `Better ↗` or `Lower is better ↓`.

### 5. Dual-Y Semiconductor Transfer & Bode Plots (`I_D–V_G`, Gain + Phase)
- Pair log-scale subthreshold current (left y-axis, solid steel blue) with linear `I_D` or transconductance `g_m` (right y-axis, muted vermilion dashed) inside ONE clean 4-spine box with inward ticks.
- **Color-match each y-axis spine, tick labels, and axis label** to its corresponding curve color, and add tiny horizontal directional arrows pointing left/right from each curve toward its y-axis!

### 6. Unsmoothed Experimental 2D Scan / AFM / Wafer Map + Marginal Profiles
- **CRITICAL ANTI-AI RULE**: For raw experimental scanning-probe (AFM/KPFM/SThM), magnetometry, or wafer maps, render raw discrete measurement pixels (`imshow(..., interpolation='nearest')` or `pcolormesh`) — NEVER blur coarse measured matrices with `bicubic` smoothing!
- Pair directly with **coordinate-registered 1D cross-section profiles** (top or side thin axis sharing `xlim`/`ylim`, connected via a dashed horizontal/vertical cut line on the 2D map).
- Place ONE crisp calibrated white/black scale bar (`add_scalebar()`) inside the lower-right corner; share ONE compact vertical colorbar across matched 2D panels rather than repeating colorbars on every tile.

### 7. Diverging Physical Field Maps (`ΔV_th`, `B_z`, Phase Shift, Residual Error)
- Anchor `0` strictly at pure white/warm cream (`make_diverging_cmap()`, `TwoSlopeNorm(vcenter=0)` or symmetric `vmin=-M, vmax=+M`) so positive vs negative physical polarity is immediately truthful and colorblind-safe.

### 8. Log-Log Scaling Laws & Noise PSD (`1/f`, Thermal Floor, Bandwidth)
- Use clean powers of 10 (`10⁰, 10², 10⁴`) with inward major + minor log ticks.
- Add an explicit **slope triangle** (`add_slope_triangle()`, e.g., `∝ f⁻¹`, `−20 dB/dec`, `∝ N⁻¹/²`) and a crisp dashed horizontal thermal/Johnson noise-floor line (`√(4k_B T R)`) with inline annotation.

### 9. Statistical Distribution Comparison (Raincloud / Box+Strip / Violin+Jitter)
- Show BOTH summary statistics (clean minimalist box/median bar + `mean ± s.d.`) AND underlying individual device/trial measurements (`n = 24` faint jittered dots) — never hide `n` behind a bare bar chart!
- Use crisp hairline **significance brackets** (`add_significance_bracket()`) and capless or micro-capped (`capsize=1.8`) error bars.

### 10. Dual-Axis Vertical-Divider Heterogeneous Benchmark Bar Charts (`Nature` `s41586-022-04992-8`)
- When comparing benchmarks with different units/scales (e.g., `% Error` on left vs `dB SNR` on right), split the single panel cleanly with a vertical hairline divider, color/arrow-key the two y-axes, print compact exact numbers cleanly above each bar, and show whisper-light horizontal guide lines only.

### 11. Negative-Space-Aware Floating Insets & Zoom Callouts
- Rather than adding a whole extra panel for a subtle sub-threshold kink or high-frequency resonance peak, tuck a borderless or thin-framed inset (`ax.inset_axes(...)`) directly into guaranteed curve-free whitespace, connected by `0.55 pt` hairline zoom box + connector lines.

### 12. Multi-Panel Shared Axes & Prefix Elimination
- In `2×3` or `1×4` comparison grids sharing identical x- or y-units, strip redundant interior tick labels and share one common axis label across the row/column; in sequential voltage/time strips, write the variable prefix ONLY on frame 1 (`V_B = −4 V`, then `−1 V`, `0 V`, `1 V`, `2 V`) to slash visual clutter by 40%.

### 13. Strict Cross-Panel Condition Color Locking (Validated in Grand Loop Epoch A1)
- When an experiment reports dynamic curves (`a`) and summary bar/scatter statistics (`c`) for the **same** set of conditions (e.g., laser powers `0.15 / 0.6 / 1.2 / 1.8 W` or PPI `500 / 750 / 1000`), assign a single shared `CONDITION_COLORS` dict so condition `k` carries the **EXACT SAME hue** across every panel — never switch colors between time-series and bars!

### 14. Right-Margin Horizon Reference Ladders & Target Crosshairs (Validated in Epoch A2 & A3)
- When reporting multiple theoretical bounds, extrapolations, and consensus values (`Science Advances` `2601.04621` Fig. 3A), call `add_horizon_ladder(ax, levels, band=...)` to place crisp inline descriptions + a razor-aligned numeric value column outside the right spine + hatched uncertainty band — never pile 4 floating annotation boxes onto the curves!
- On scaling or trade-off plots (`ICLR` `2608.27578` Fig. 2b, e), pair `add_target_crosshair(ax, x*, y*, label)` with `plot_regime_bands(ax, regimes, axis="y")` and tight multi-panel gutters (`wspace <= 0.28`, `hspace <= 0.34`) so visual density lands comfortably inside the `65–82%` publication sweet spot.
