# Fig. 1 Engineering, Chip & Instrumentation Blueprints

Distilled from **`385` real Fig. 1 hero figures** and **60 full-resolution VLM art-director dissections** across *Nature*, *Nature Electronics*, *Nature Photonics*, *Nature Nanotechnology*, *Microsystems & Nanoengineering*, *Science*, *Science Advances*, *IEEE TPAMI*, *ICLR*, and *IEEE Chip/Instrumentation*.

---

## Core Principle: A Fig. 1 Must Prove a Causal Chain, Not Decorate a Title

Every great engineering Fig. 1 answers **four questions in one visual scan** (Left → Right or Top-Left → Bottom-Right Z-flow):
1. **Physical/System Anchor** — What is the real hardware, chip, probe, optical bench, or physical mechanism?
2. **Architectural Innovation** — How do the layers, circuits, waveguides, or algorithm blocks work together?
3. **Signal / Mechanism Proof** — What concrete physical signal, cross-section, or waveform happens inside?
4. **Headline Breakthrough Metric** — How much better is it vs. state of the art (1 compact quantitative panel or Pareto frontier)?

---

## The 8 Proven Fig. 1 Structural Archetypes

### Blueprint 1 — Chip-Centric Hub-and-Spoke (`Nature`, NeuRRAM `s41586-022-04992-8`)
- **Best for**: ASICs, AI accelerators, SoCs, compute-in-memory, sensor readout chips.
- **Grid (`183 × 118 mm`, aspect ~1.55)**:
  - **Left column (`24%` width)**: Vertical cross-layer co-optimization stack (`Algorithm ↔ Architecture ↔ Circuit ↔ Device`).
  - **Center anchor (`30%` width)**: Authentic dark-field optical silicon die photograph (or crisp pinout chip floorplan) with a subtle dark translucent horizontal scrim band stating die specs (`48 cores · 180 nm CMOS · 2.4 mm²`).
  - **Right column (`42%` width)**: Three stacked proof panels fed by three flat, borderless, muted narrative ribbons (`#E7C3BE` / `#DCE8F5`): (i) application versatility taxonomy, (ii) semi-log EDP/FoM Pareto frontier vs cited papers, (iii) headline measured-vs-baseline bar comparison with explicit `Lower is better` arrow.

### Blueprint 2 — Macro-to-RTL Hierarchical Zoom Cascade (`Nature Electronics`, IBM HERMES `s41928-023-01010-1`)
- **Best for**: Multi-core chips, NoCs, FPGA/ASIC pipelines, mixed-signal AFE+DSP systems.
- **Grid (`183 × 140 mm` or `2×2` aspect `0.90–1.35`)**:
  - **`a` (Top-left)**: Full GDSII / wafer / physical die photo (`12 mm × 12 mm` with white double-headed dimension arrows).
  - **`b` (Top-right)**: Abstracted `N×N` core/NoC floorplan with strict 90° Manhattan routing and one bottom horizontal legend bar.
  - **`c` (Bottom-left)**: Zoomed single core microarchitecture with circled operational step indices (`①–⑨`) and 1:1 locked block colors from `b`.
  - **`d` (Bottom-right)**: Cycle-accurate digital/analog datapath (`MUX`, `ADC`, `FMA`, bus-width slashes `/16 bit`, clock-delay ticks `-|`).

### Blueprint 3 — Device-Top / Quantitative-Strip-Bottom Hybrid (`Nature Electronics`, `s41928-021-00670-1` & `s41928-022-00779-x`)
- **Best for**: Transistors, MEMS sensors, photodetectors, AFM/nanometrology probes, semiconductor devices.
- **Grid (`183 × 105 mm`, aspect ~1.75)**:
  - **Top tier (`55%` height)**: Left-to-right flow of `a` 3D orthographic/isometric device stack with **flush-right elbow callouts** → `b` 2D physical cross-section / drift-diffusion / equivalent-circuit mechanism → `c` optical/SEM micrograph with scale bar (or key headline J–V / signal curve).
  - **Bottom tier (`45%` height)**: 3 or 4 strictly equal-height, baseline-aligned characterization plots (`d, e, f, g`) using monochrome sequential sweeps + 1 crimson/blue hero highlight and ZERO redundant plot titles.

### Blueprint 4 — Asymmetric Hardware-Left / Proof-Right Split (`Nature`, `s41586-023-06927-3` & `Nature Photonics`)
- **Best for**: Precision scientific instruments, optical/laser benches, quantum/atomic setups, AFM/SPM closed-loop instruments.
- **Grid (`183 × 104 mm`, aspect ~1.75)**:
  - **Left half (`48%` width)**: Tall zoned hardware/instrument architecture (`Storage / Sample Zone → Sensing / Transduction Zone → Optical/Electrical Readout Zone`) with strict vertical alignment and feathered translucent beam washes.
  - **Right half (`50%` width)**: Two stacked paired schematic-plus-data modules — e.g., top: physical zoom + 1D slice projected via dashed lines to 2D scan heatmap; bottom: compact closed-loop `Sensor → LNA/Lock-in → FPGA → Piezo Actuator` monochrome feedback schematic beside measured noise PSD & signal histogram.

### Blueprint 5 — Microscopy-Left / Cleanroom-CAD-Right (`Nature Electronics`, `s41928-022-00727-9`)
- **Best for**: Nanofabrication, trench/FinFET/MEMS metrology, wafer-scale processes.
- **Grid (`183 × 118 mm`, aspect ~1.55)**:
  - **Left half**: High-contrast grayscale plan-view SEM (`a`) stacked over along-feature cross-section TEM (`b`), using **cut-plane dash-style pairing** (long-dashed cut line on `a` → long-dashed frame on `b`; short-dotted cut line → short-dotted frame on `c`).
  - **Right half**: False-colored cross-section (`c`) beside orthographic 3D cutaway (`d`), sitting above a 2×3 isometric fabrication process sequence `e(i)–(vi)` locked to one 4-hue cleanroom material palette (`I–VII` horizontal key at bottom).

### Blueprint 6 — Two-Tier Software-Control-to-Hardware Cutaway (`Nature`, Tokamak Control `s41586-021-04301-9`)
- **Best for**: AI-for-Hardware, closed-loop instrument control, smart sensing, physics-informed robotics/semiconductor control.
- **Grid (`183 × 104 mm`, aspect ~1.76)** divided horizontally by a single full-width hairline rule:
  - **Top tier (`a–c`)**: Training/calibration loop (`a`) expanding left-to-right into borderless low-chroma tinted subsystem zones (`b` Digital Twin / Physical Simulator in soft mint `#EAF4EC`, `c` Policy / Controller in soft blush `#F9EAE8`).
  - **Bottom tier (`d–h`)**: Side-by-side `Proposed Compact Controller` vs `Legacy Multi-Loop Control` box → dashed zoom into `Real-time FPGA/ASIC` → matte 2.5D hardware cutaway → dashed projection into 2D physical cross-section. **Lock `{a, m, t, r}` variable colors** identically across wires, boxes, and italic math tuples!

### Blueprint 7 — Comparative Paradigm Diff Stack (`IEEE TPAMI` & `ICLR`, `2507.04049`, `2411.12177`)
- **Best for**: Algorithm/architecture papers in TPAMI, ICLR, DAC, TCAD where the contribution is replacing an older paradigm.
- **Grid (`181.8 × 90 mm` for TPAMI or `139.7 × 70 mm` for ICLR, aspect ~2.0)**:
  - Stack 2 or 3 horizontally aligned rows (`(a) Conventional Baseline`, `(b) Prior Two-Stage Method`, `(c) Proposed Unified Architecture (Ours)`) with **identical locked input left edge and output right edge**.
  - Render `(a)` and `(b)` in calm neutral slate/grays (`#F1F5F9` / `#64748B`), highlight ONLY the structural bottleneck with a muted red cross (`×`), and give `(c) Ours` the single restrained editorial blue/teal accent + bold title.

### Blueprint 8 — Hardware-Lowering / Unrolled DSP Horizontal Spine (`IEEE TPAMI`, `2407.00736`, `2508.04190`)
- **Best for**: Compilers, EDA flows, ISP/DSP pipelines, hardware-unrolled iterative solvers.
- **Grid (`181.8 × 78 mm`, aspect ~2.3)**:
  - Rigid central horizontal spine of 4–5 progressive lowering stages (`Specification → IR / Graph → Mapping / Optimization → Hardware Bitstream / Physical Silicon`), with orthogonal upper feedback loops and lower physical-constraint/calibration insets, anchored by a full-span bottom scope ruler (`Software Abstraction` ↔ `Physical Implementation`).

---

## Signature Engineering Visual Idioms (High Craftsmanship, Zero AI Slop)

1. **Architectural Flush-Right Elbow Callouts**: Route layer pointer lines from a 3D stack horizontally to one shared vertical alignment line, placing labels neatly on horizontal shelves. Never scatter crooked diagonal leader lines at random angles.
2. **Wire-Break Inline Signal Labels**: Break routing strokes cleanly (`2–3 mm` white gap) around short italic variable names (`V_bias`, `z`, `ΔV_th`, `clk`) instead of colliding text next to wires.
3. **Physical-to-Equivalent-Circuit Mapping**: Place a clean double-headed equivalence arrow (`⇔`) directly between a device cross-section (electrodes, dielectric, trench) and its canonical lump-element circuit (`R_c`, `C_ox`, `V_th`, IEC ground).
4. **Corner-Radius Hierarchy**: Sharp `90°` corners (`rx = 0–0.6 mm`) for physical chip/wafer layers, plot frames, micrograph crops, and RTL/circuit modules; soft `rx = 1.6–2.4 mm` dashed containers strictly for conceptual/subsystem grouping zones.
5. **Cross-Gutter Conduit Continuity**: Let a physical signal (optical fiber, electrical feedthrough, feedback wire) traverse cleanly across an inter-panel gutter from the output port of Panel `a` straight into the input port of Panel `b`.
6. **Embedded Mini-Waveforms Inside Blocks**: Replace vague text boxes like `"Low-Pass Filter"` or `"Lock-in Amplifier"` with crisp miniature vector Bode/spectrum/pulse icons (`mini_waveform()` in `svg_fig1_composer.py`).
7. **Carry 3D Physical Vocabulary Across ALL Sub-Panels (`isometric_slab_stack`)**: Never draw rich 3D tilted optical/hardware planes in Panels `a–b` and then regress into flat 2D rounded-rectangle flowcharts in Panels `c–e`! For optical neural networks (`D²NN`, `D-NIN`, `D-RNN`), 3D CNNs, and stacked tensor/photonic layers, use `isometric_slab_stack()` arranged along diagonal perspective axes or curved recurrent arches directly on `#FFFFFF`.
8. **Single-Object Optical Detection Shorthand (`imaging_beam_to_ccd`)**: For cold-atom, microscopy, and photonics readout panels, prefer a single 3D translucent imaging beam illuminating separated targets and projecting directly onto a tilted 3D CCD plate (`imaging_beam_to_ccd()`) or a realistic 600 DPI simulated absorption image + marginal `I(z)` trace over multi-box text pipelines.
9. **3D Point Cloud / Mesh Architectural Continuity (ICLR / CVPR / TPAMI)**: For 3D vision backbones, project dense (`N >= 1,000` with small crisp dots and depth-sorted alpha) 3D silhouettes, apply true FPS+kNN color clustering, and **carry the exact patch colors directly into the Transformer token matrix rows** so readers visually see `P₀ → P₁ → P₂` progressive token merging without reading a single paragraph.
10. **Concrete Walk-Through Numbers + Hatch-Shaded Don't-Care Cells (Grand Loop Epoch B)**: In hardware accelerator & memory-mapping Fig. 1s (TCAM/ACAM, CIM quantization, lookup tables), prefer concrete traceable numeric inputs (`f₁ = 0.4, f₂ = 0.5`) over abstract `t₀, t₁` symbols, encode masked / don't-care (`X`) cells with colorblind-safe diagonal hatching (`add_hatch_pattern()`), and use standardized `rf_frontend_glyph()` & `tia_stage()` circuit primitives instead of labeled rectangles.
11. **Hub-and-Spoke System-Boundary & Column-Aligned Capability Strip (Grand Loop Epoch C — *Nature* Coscientist)**: For autonomous agent, cyber-physical, or multi-tool laboratory systems, place the central orchestrator (`Planner` / `Controller`) at the geometric center inside a crisp `hub_boundary_frame()` radiating directional commands outward to external physical/internet tools outside the boundary. Directly align the bottom capability/task strip column-by-column underneath the exact top modules responsible for each task, and when real benchtop hardware exists, embed a crisp lab photograph with hairline leader callouts (`photo_callout_overlay()`).
12. **Asymmetric `1 (Shared Core Mechanism) + K (Downstream Tasks)` Split Layout (Grand Loop Epoch C — *IEEE TPAMI* 3DGS)**: For survey and multi-task method Fig. 1s sharing one core representation (e.g., 3D Gaussian Splatting, Foundation Models, Neural Fields), dedicate the left half to the **shared core mechanism** (including an inline `param_tuple_strip()` like `[x | c | q | s | σ]` beside the physical primitive) and fan `K` crisp arrows directly into `(a)..(c)` stacked downstream task panels on the right—eliminating redundant repeated pipeline boxes.
13. **Chip & Architecture "Show-Not-Prose" Hardware Idioms (Grand Loop Epoch D — *Harmonia*, *HPIM*, *UltraScale FPGA*)**: In silicon/accelerator Fig. 1s, avoid dense prose bottleneck sentences; instead use iconic hardware visual shorthand: `mini_roofline_plot()` for compute-vs-memory bottlenecks, `memory_cylinder(..., ghost_h=..., shrink_label="↓67%")` for physical memory/KV-cache footprint reduction, right-aligned tabular metric columns (`BW | Lat.`) beside memory pyramids, and closed-loop `req_badge()` (`Req ①–④` → `✓ Req ①–④`) linking workload demands directly onto hardware subsystems. Keep main block labels large (`>= 5.5–7.5 pt`) for effortless single-glance readability.
14. **Neural Network Architecture Shape-Semantic Grammar & Asymmetric Packing (Grand Loop Epoch E — *Graph SSM*, *MPQ-DMv2*, *hpFNO*)**: Lock consistent geometric shape semantics across every neural architecture diagram: `tensor_cube()` for 3D weight/activation/KV tensors (with optional dashed `crop_box` for SVD Top-`r` or token slicing), `trapezoid_bottleneck()` for encoders/decoders/LoRA projections, circles for pure mathematical/spectral ops (`+, ×, σ, ℱ`), sharp rectangles for learned modules, and `curved_arc_arrow()` for self-attention, skip connections, and graph message passing. Prefer asymmetric functional packing (`2 + 1` L-split or borderless split-canvas equivalence) over three monotonous equal-width boxes.
