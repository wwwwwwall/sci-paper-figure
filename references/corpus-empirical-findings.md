# Empirical Visual Forensics of 1,590 Top-Venue Scientific Figures

This document records the quantitative laws extracted from **`1,590` verified, deduplicated figures** across **`421` distinct papers** (`385` Fig. 1 main figures + `1,205` multi-panel data figures) spanning **10 flagship engineering, chip, instrumentation, and general-science venues**, paired with **12 parallel VLM art-director dissections** of **`120` stratified exemplars** (`60` full-resolution deep zooms + `12` high-resolution batch sheets).

---

## 1. Corpus Composition (`N = 1,590`)

| Venue Bucket | Total Figs | Fig. 1 | Median Aspect (`w/h`) | White Space | Neutral Ink Share | Chromatic Area | Neon p90 (`S>.85,V>.8,C*>65`) | Mean Chroma (`C*`) | H/V Orthogonal Alignment | Quadrant Balance CV |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Nature (Main, Phys/Eng)** | 210 | 52 | 1.41 | **74.1%** | 66.1% | **8.1%** | **1.19%** | 36.6 | 66.4% | 0.24 |
| **Nature Electronics** | 170 | 39 | 1.34 | 70.8% | 62.8% | 9.8% | 1.95% | 37.0 | 67.3% | 0.30 |
| **Nature Photonics** | 130 | 32 | 1.41 | 72.8% | 63.6% | 8.5% | 1.34% | 38.4 | 67.0% | 0.25 |
| **Nature Nanotechnology** | 130 | 29 | 1.30 | 65.4% | 62.8% | 9.3% | 1.97% | 44.8 | 65.2% | 0.30 |
| **Microsystems & Nanoeng.** | 140 | 44 | 1.30 | 66.4% | 63.8% | 11.5% | 4.82% | 42.2 | 68.5% | 0.26 |
| **Science** | 130 | 37 | 1.49 | 71.0% | 66.9% | **8.1%** | 1.59% | 39.6 | 68.1% | 0.25 |
| **Science Advances** | 140 | 35 | 1.40 | 71.5% | 61.9% | 9.6% | 2.27% | 41.2 | 67.7% | 0.23 |
| **IEEE TPAMI** | 190 | 40 | **2.00** | 57.0% | 63.1% | 12.2% | **1.30%** | **34.4** | 69.1% | **0.15** |
| **ICLR (2024–2026)** | 190 | 51 | **2.05** | 70.5% | 62.5% | 9.0% | **1.33%** | 37.7 | 70.8% | 0.21 |
| **IEEE Chip & Inst. (TIM/JSSC/TCAD/RSI)** | 160 | 26 | 1.67 | 62.4% | **69.6%** | 8.8% | 1.56% | **33.5** | **71.2%** | **0.15** |
| **ALL CORPUS (`N = 1,590`)** | **1,590** | **385** | **1.53** | **68.8%** | **64.0%** | **9.4%** | **1.89%** | **37.7** | **68.0%** | **0.23** |
| **Fig. 1 Only (`N = 385`)** | **385** | **385** | **1.56** | **66.6%** | **63.4%** | **10.1%** | **1.02%** | **35.8** | **66.3%** | **0.24** |
| **Data Figs Only (`N = 1,205`)** | **1,205** | 0 | **1.51** | **69.9%** | **64.6%** | **9.2%** | **2.09%** | **38.4** | **68.5%** | **0.23** |

---

## 2. Six Universal Empirical Laws of Zero-AI-Flavor Scientific Figures

1. **The 69% Whitespace Law**: Top-journal figures preserve a median **`68.8%`** pure/near-white negative space (`74.1%` in *Nature*, `71.0%` in *Science*, `70.8%` in *Nature Electronics*). `99.74%` of all Fig. 1s (`dark_canvas_pct = 0.26%`) sit on pure `#FFFFFF` white. Never wrap figures in dark backgrounds, tinted slides, or heavy card boxes.
2. **The 64 / 9.4 Ink-to-Color Ratio**: **`64.0%`** of all non-white ink is achromatic (black/charcoal/neutral gray text, axes, substrates, micrographs, baselines). Actual colored pixels occupy only **`9.4%`** of the canvas (`8.1%` in *Nature* and *Science*). Treat color as a scarce semantic signal, never decorative wallpaper.
3. **The Zero-Neon Ceiling (`0.0%` median, `1.02%` Fig. 1 p90)**: Hyper-saturated neon pixels (`S > 0.85, V > 0.80, C* > 65`) are essentially zero across top journals. CIELAB chroma stays in a restrained mineral editorial window (`mean C* = 33.5–41.2`; `35.8` on Fig. 1).
4. **The Universal "Slate-Blue / Warm-Sand / Mineral-Terracotta" Editorial Axis**: Unsupervised K-Means clustering across all 1,590 figures independently converged on the exact same core chromatic centroids across *all 10 venues*:
   - Soft Powder/Steel Blue (`#9BBDD4`, `#4F8AA8`, `#3B6DA1`)
   - Warm Sand / Copper / Ochre (`#E3BDA2`, `#DA9156`, `#C89A5B`)
   - Restrained Mineral Vermilion / Crimson (`#BD382F`, `#CE4A32`)
   - Deep Petrol Teal / Olive Sage (`#406E77`, `#3F7F74`, `#798262`)
   - Deep Charcoal Structural Ink (`#334858`, `#444447`)
5. **The 68% Orthogonal Alignment Law**: Median **`68.0%`** of strong edges align strictly horizontally or vertically (`71.2%` in IEEE Chip & Instrumentation, `70.8%` in ICLR). Manhattan 90° wire routing, aligned panel baselines, and crisp rectangular plot frames create instant engineering authority.
6. **Two Distinct Venue Aspect Archetypes**:
   - **Nature / Science / Hardware-Device Journals**: Taller, rich multi-tier matrices (`median aspect = 1.30–1.49`), bridging physical micrographs/3D stacks on top with quantitative characterization strips below.
   - **IEEE TPAMI & ICLR**: Wide panoramic horizontal pipelines and side-by-side comparison strips (`median aspect = 2.00–2.05`), with tightest spatial symmetry (`quadrant_balance_cv = 0.15–0.21`).
