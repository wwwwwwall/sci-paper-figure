# Target Venue Typography, Geometry & Formatting Specifications

Always set figure physical width in **millimeters** (or exact inches) from line 1 of code—NEVER generate at arbitrary `figsize=(10, 6)` and shrink later in LaTeX!

---

## 1. Exact Physical Dimensions & Typography Matrix

| Venue Profile (`--venue`) | Single Col | 1.5 Col | Double Col (Full Width) | Ideal Aspect (`w/h`) | Primary Font Family | Math Font | Body / Axis / Tick Size | Panel Label Format | Plot Frame & Ticks |
|---|---|---|---|---|---|---|---|---|---|
| **`nature`** (*Nature*, *Nat. Electron.*, *Nat. Photon.*, *Nat. Nanotechnol.*, *Microsyst. Nanoeng.*) | `89 mm` (`3.50 in`) | `120 mm` (`4.72 in`) | **`183 mm`** (`7.20 in`) | `1.30–1.65` (multi-row Fig. 1 up to `183 × 135 mm`) | **Helvetica / Arial** | `stixsans` | Axis `6.5–7 pt`, Tick `6 pt`, Panel `8–9 pt` | Bare **bold lowercase** `a`, `b`, `c` flush top-left | Line/bar: top & right spines OFF, outward ticks; Physics/IV/heatmap: thin 4-side box (`0.6 pt`), inward ticks; **0 gridlines** |
| **`science`** (*Science*, *Science Advances*) | `55 mm` (`2.17 in`) | `120 mm` (`4.72 in`) | **`184 mm`** (`7.24 in`) | `1.35–1.65` | **Helvetica / Arial** | `stixsans` | Axis `6.5–7.5 pt`, Tick `6–6.5 pt`, Panel `8.5–9 pt` | Bare **bold uppercase** `A`, `B`, `C` flush top-left | Thin 4-side box with inward ticks (physics/optics) OR open L-frame with outward ticks (trends); **0 gridlines** |
| **`tpami`** (*IEEE TPAMI* & *IEEE Trans.*) | `88.9 mm` (`3.50 in`) | `135 mm` | **`181.8 mm`** (`7.16 in`) | **`1.85–2.35`** (wide horizontal pipeline/strips) | **Times New Roman / STIXGeneral** (serif) | `stix` | Axis `7.5–8.5 pt`, Tick `7 pt`, Panel `8–8.5 pt` | Lowercase parenthetical `(a)`, `(b)`, `(c)` (below panel or top-left) | Open L-frame or crisp 4-side hairline box; whisper-light dashed y-grid allowed on ablations |
| **`iclr`** (*ICLR / NeurIPS / ICML*) | `139.7 mm` (`5.50 in`, full textwidth) | `139.7 mm` | **`139.7 mm`** (`5.50 in`) | **`1.80–2.30`** (horizontal 1×3 / 1×4 or 3-over-2) | **Helvetica** (modern) or **Times / Computer Modern** (matching paper) | `stixsans` / `stix` | Axis `7.5–8.5 pt`, Tick `6.8–7.5 pt`, Panel `8 pt` | `(a)`, `(b)`, `(c)` with concise regular-weight subheader | Open L-frame, whisper-light `#E2E8F0` horizontal grid on bar/scaling plots, frameless legend |
| **`ieee_chip`** (*ISSCC, JSSC, TCAD, TIM, DAC, MICRO, RSI*) | `88.9 mm` (`3.50 in`) | `135 mm` | **`181.8 mm`** (`7.16 in`) | `1.50–1.95` | **Helvetica / Arial** | `stixsans` | Axis `7–8 pt`, Tick `6.5–7 pt`, Panel `8 pt` | `(a)`, `(b)`, `(c)` bold flush top-left | Thin 4-side closed box (`0.65 pt`), inward ticks, hairline zero/reference lines, **highest neutral ink (~70%)** |

---

## 2. Stroke-Weight Hierarchy (Universal Print Calibration)

Maintain a strict **3-tier stroke hierarchy** (never draw everything at `1.5 pt`!):
- **Tier 1 — Data Hero / Active Signal Path**: `1.25 – 1.60 pt` (`0.44 – 0.56 mm`) — measured device curve, proposed architecture path, primary optical/electrical conduit.
- **Tier 2 — Secondary Baselines / Module Borders / Routing Wires**: `0.75 – 1.00 pt` (`0.26 – 0.35 mm`) — competing baselines, IC block outlines, Manhattan signal wires.
- **Tier 3 — Structural Infrastructure**: `0.50 – 0.70 pt` (`0.18 – 0.25 mm`) — plot axes, ticks, error-bar stems, dashed zoom frustums, reference thresholds, dimension bars, subsystem dashed containers.

---

## 3. Empirical Linter Target Ranges (`N = 1,590` Calibration)

| Metric | Nature / Nat. HW | Science Family | IEEE TPAMI / ICLR | IEEE Chip & Inst. |
|---|---|---|---|---|
| Outer border luminance | `>= 0.96` (`#FFFFFF`) | `>= 0.96` (`#FFFFFF`) | `>= 0.95` | `>= 0.95` |
| Whitespace (`near_white_ratio`) | `55% – 82%` (med `71%`) | `55% – 82%` (med `71%`) | `45% – 80%` (med `64%`) | `48% – 80%` (med `62%`) |
| Neutral ink share | `>= 48%` (med `64%`) | `>= 48%` (med `64%`) | `>= 46%` (med `63%`) | `>= 52%` (med `70%`) |
| Chromatic canvas area | `4% – 20%` (med `9%`) | `4% – 20%` (med `9%`) | `4% – 22%` (med `11%`) | `3% – 18%` (med `9%`) |
| Neon pixels (`S>.85,V>.8,C*>65`) | **`<= 1.5%`** (med `0.0%`) | **`<= 1.8%`** (med `0.0%`) | **`<= 1.3%`** (med `0.0%`) | **`<= 1.5%`** (med `0.0%`) |
| Mean chromatic `C*` (CIELAB) | `28 – 48` (med `38`) | `28 – 50` (med `40`) | `26 – 44` (med `36`) | `24 – 42` (med `34`) |
| H/V orthogonal alignment | `>= 60%` (med `67%`) | `>= 60%` (med `68%`) | `>= 63%` (med `70%`) | `>= 64%` (med `71%`) |
| Quadrant balance CV | `<= 0.42` (med `0.26`) | `<= 0.42` (med `0.24`) | `<= 0.36` (med `0.18`) | `<= 0.34` (med `0.15`) |

---

## 4. Export Checklist

- **Always output 3 files**:
  1. `.pdf` — True vector PDF (`pdf.fonttype = 42` or Chrome headless PDF) for LaTeX `\includegraphics`.
  2. `.svg` — Editable vector SVG (`svg.fonttype = 'none'`) so the author can fine-tune any label in Adobe Illustrator / Inkscape.
  3. `.png` — High-DPI (`300–600 DPI`) raster preview for automated linting (`figure_linter.py`) and mandatory visual self-inspection (`read_file`).
