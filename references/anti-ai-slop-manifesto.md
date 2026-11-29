# The Anti-AI-Slop Manifesto: 26 Iron Bans for Top-Journal Figures

Every rule below was empirically validated across **`1,590` real figures** and independently flagged by our **12 VLM visual critics** inspecting **`120` top-venue exemplars**. Violating even 2–3 of these rules immediately triggers the unmistakable "AI-generated / LLM-scripted" look.

---

## Category A — Canvas, Color & Materiality Bans (Kill the "AI Art" Look)

1. **BAN Dark-Mode / Cyberpunk / Glowing Neon Canvases**
   - *Evidence*: `99.74%` of real Fig. 1s sit on pure `#FFFFFF` (`border_lum = 1.000`); neon pixel p90 is `1.02%`.
   - *Do instead*: Pure `#FFFFFF` canvas (`60–75%` whitespace); quarantine dark regions strictly inside authentic SEM/TEM/dark-field die micrographs or fluorescence insets.
2. **BAN Drop Shadows, Glassmorphism, 3D Glossy Bevels & Decorative Gradients**
   - *Evidence*: 0% of inspected *Nature*, *Nature Electronics*, *Science*, *TPAMI*, and *ICLR* diagrams use CSS/PPT drop shadows or glossy cards.
   - *Do instead*: Flat matte fills, crisp `0.6–0.9 pt` strokes, and true directional orthographic facet luminance (top lightest, left medium, right darkest) for 2.5D chip/wafer layers. Reserve soft feathered alpha gradients *solely* for physical light beams, lasers, or plasma plumes.
3. **BAN Default Matplotlib `tab10`, `jet`, `rainbow`, and Pure Primary RGB (`#FF0000`, `#00FF00`, `#0000FF`)**
   - *Evidence*: Corpus median CIELAB chroma is `37.7` (`35.8` for Fig. 1; `33.5` for IEEE Chip/Inst).
   - *Do instead*: Use empirically grounded mineral/editorial palettes (`empirical_palettes.json`) with `60–75%` neutral structural ink and `<15%` chromatic canvas area.
4. **BAN Arbitrary Rainbow Coloring of Adjacent Blocks (Color Without Semantics)**
   - *Evidence*: Top figures lock 1 hue = 1 physical layer, signal domain, or method across *every* subpanel (e.g., identical silicon/oxide/metal colors across TEM, 3D cutaway, and fab steps; identical signal hue in wire, block, equation token, and plot curve).
   - *Do instead*: Keep neutral blocks in pale `#F7F8FA` / `#FFFFFF` with `#334155` borders; assign chromatic accents only to distinct physical/functional roles and hold them invariant across the entire figure.
5. **BAN Fake AI-Generated Raster Hardware Clipart (Melted Text, Glowing Brains, Impossible Pinouts)**
   - *Evidence*: Real chip/instrument Fig. 1s combine authentic micrographs/photos (with calibrated scale bars) and mathematically exact vector geometry (real `6×8` core array, exact `127`-qubit heavy-hex graph, true CMOS layer order `Si → STI → Gate → ILD → M1–M5`).
   - *Do instead*: Always construct Fig. 1 in pure editable vector SVG/PDF (`svg_fig1_composer.py`), embedding real experimental micrographs or 600 DPI Matplotlib subpanels losslessly when needed.

---

## Category B — Typography & Labeling Bans (Kill the "LLM Script" Look)

6. **BAN Redundant Giant Centered Titles Above Every Subplot**
   - *Evidence*: Unanimously flagged by ALL 12 VLM critics. Almost zero *Nature*, *Nature Electronics*, *Nature Photonics*, and *Science* quantitative data panels carry top titles like `"Figure 1a: Transfer Characteristics Comparison"`.
   - *Do instead*: Let bold panel letter (`a`, `b`, `c`) + precise axis labels with SI units + compact interior condition annotations (`V_DS = 1 V`, `T = 300 K`, `n = 12`) carry the meaning. Use short inline headers only when naming distinct architectural modules.
7. **BAN Cluttered Boxed Legends Covering Data Curves**
   - *Evidence*: Top journals overwhelmingly use **direct inline endpoint labeling** (matching curve color) or frameless legends tucked into guaranteed negative space.
   - *Do instead*: Use `direct_label()` next to curves; for parametric bias/temperature sweeps (`V_GS = 0..5 V`), **BAN 6-row legends** and use a single monochrome luminance ramp + one directional sweep arrow!
8. **BAN Wrong Panel-Letter Format for the Target Venue**
   - *Nature / Nature Electronics / Nature Photonics / Nature Nanotech / Microsystems*: bare bold **lowercase** sans-serif `a`, `b`, `c` flush top-left outside the frame (NEVER `(a)`, NEVER `A`, NEVER circled colored badges).
   - *Science / Science Advances*: bold **uppercase** sans-serif `A`, `B`, `C` flush top-left (or journal-consistent lowercase when matching arXiv preprint house style, never mixed within one figure).
   - *IEEE TPAMI / ICLR / IEEE Chip & Inst.*: `(a)`, `(b)`, `(c)` lowercase parenthetical (placed consistently top-left or centered below subpanel).
9. **BAN Sloppy Scientific Typography**
   - *Do instead*: Italicize physical/math variables (`V_GS`, `I_DS`, `R_C`, `ΔT`, `f_0`), keep units and chemical formulas upright (`nm`, `μV Hz⁻¹/²`, `SiO₂`, `MoS₂`), use real Unicode minus `−` and en-dash `–`, format large integers cleanly (`1,000`), and never leave tiny illegible `<5 pt` text after scaling to final journal column width.
10. **BAN Generic Emoji / SaaS Lucide / Flaticon Clipart Icons**
    - *Do instead*: Use canonical minimalist engineering glyphs: IEEE op-amp triangle, chamfered pentagon ADC, trapezoid MUX, 3-terminal MOSFET, zigzag resistor, open-triangle ground, fiber coil, 45° beamsplitter, photodiode diode symbol, or crisp wire-frame IC chip outline.

---

## Category C — Layout, Routing & Geometry Bans (Kill the "PowerPoint / Flowchart" Look)

11. **BAN Floating Rounded "SaaS Dashboard Cards" with Thick Colored Header Bars**
    - *Evidence*: Hardware modules, circuit gates, micrograph crops, and plot frames in *Nature Electronics* and *IEEE* use crisp 90° sharp corners (`rx=0–1.2 mm`) and thin `0.6–0.9 pt` borders; rounded corners are reserved strictly for soft conceptual wrappers or dashed domain zones.
12. **BAN Diagonal Spaghetti Arrows & Fat Beveled PowerPoint Block Arrows**
    - *Evidence*: Corpus median H/V orthogonal alignment is `68.0%` (`71.2%` in IEEE Chip/Inst).
    - *Do instead*: Route signal/control wires strictly orthogonally (Manhattan 90° with tiny crisp arrowheads and circular tap dots); break wire strokes cleanly around inline signal names (`m`, `a`, `clk`) instead of colliding text beside strokes.
13. **BAN Misaligned Panel Baselines & Asymmetric Dead Corners**
    - *Evidence*: Corpus median quadrant balance CV is `0.23` (`0.15` in IEEE TPAMI / Chip).
    - *Do instead*: Lock panel edges, y-axes, and row baselines to a shared millimeter grid with uniform tight gutters (`2.5–4.5 mm`).
14. **BAN Unlinked Multi-Scale Panels**
    - *Do instead*: Explicitly connect macro-to-micro views using dashed projection frustums, matching cut-plane dash styles (long-dash cut line → long-dash TEM border; short-dot cut line → short-dot border), or cross-gutter continuous optical/electrical conduits.

---

## Category D — Data Visualization & Integrity Bans (Kill the "Synthetic Plot" Look)

15. **BAN Default Matplotlib Background Gridlines & Heavy 1.5 pt Axes**
    - *Evidence*: Nearly 100% of inspected *Nature*, *Nature Electronics*, *Nature Photonics*, and *Science* plots have **ZERO interior gridlines** (except whisper-light horizontal guides on bar/ablation charts) and hairline `0.55–0.75 pt` axes.
16. **BAN Bicubic / Gaussian Smoothing on Coarse Experimental 2D Scan Matrices**
    - *Evidence*: Flagged across *Science* (`science__2403.01057`) and *IEEE Instrumentation* (`ieee_chip_inst__2508.20834`): real experimental AFM/magnetometry/wafer maps render raw discrete voxels (`interpolation='nearest'` / `pcolormesh`), reserving smooth contours strictly for forward-model analytical simulations.
17. **BAN Redundant Per-Panel Colorbars & Unanchored Diverging Colormaps**
    - *Do instead*: Share ONE vertical/horizontal colorbar across matched heatmap comparisons; anchor diverging physical fields (`ΔV`, `B_z`, phase, error) symmetrically at `0 = pure white/cream`; use perceptually uniform sequential ramps (`cividis`, `inferno`, custom slate-teal-amber) rather than `jet`.
18. **BAN Cartoon-Smooth Data Without Uncertainty or Hierarchy**
    - *Do instead*: Show real experimental scatter (hollow/translucent markers) beneath analytical/model curves, capless or micro-capped hairline error bars / shaded `±1 s.d.` ribbons, explicit sample sizes (`n`), calibrated scale bars on every micrograph, and clear foreground (hero solid bold) vs background (receded slate/dashed baselines) visual hierarchy.

---

## Category E — Blind Head-to-Head Upgrades (Validated Against Real Published Fig. 1s)

19. **BAN Text-Bullet Boxes When Micro-Schematic Glyphs Tell It Faster ("Show, Don't Bullet-List")**
    - *Evidence*: Blind head-to-head comparison against *IEEE NeuroSim V1.5* (`2505.02314`) and *Nature Electronics* (`s41928-022-00838-3`) revealed that real top-venue Fig. 1s draw compact circuit/device icons (`FeFET`, `1T1R RRAM`, `nvCap`, mini MLP readout, parallel multi-channel waveforms) inside parameter blocks instead of 4-line bullet lists.
    - *Do instead*: Use `device_micro_glyph()`, `mlp_mini_glyph()`, `memristor_crossbar_2d()`, `nonlinear_crystal_3d()`, and `mini_waveform()` inside `svg_fig1_composer.py`.
20. **BAN Reflexive Outer Dashed Frames Around Every Tier in *Nature* Conceptual Comparisons**
    - *Evidence*: In *Nature Electronics* (`s41928-022-00838-3`), tiers `a`, `b`, `c` sit directly on pure `#FFFFFF` negative space without enclosing each full row in a dashed border—yielding bolder iconic visual punch. Reserve dashed zone enclosures strictly for true physical subsystem domains (`AFE & DSP`, `Cryostat`, `Software vs. Hardware`).
21. **BAN "SaaS Dashboard Column Cards" on Academic Pipelines (Equal-Height Cards + Solid Dark Top Banners × N)**
    - *Evidence*: Unsealed Round 3 *IEEE TPAMI* comparison (`2407.00736`) exposed that wrapping sequential pipeline stages inside 5 identical tall vertical cards with dark solid colored top header bars looks like a web SaaS pricing deck rather than a scholarly survey diagram.
    - *Do instead*: Float core technical artifacts (circuits, unitary matrices, coupling graphs, QPU dies) directly along a **single horizontal central spine on `#FFFFFF`**, branch taxonomy lists (`Targets`, `Methods`) cleanly above and below via calligraphic `curly_brace()`, and anchor macro-phases at the bottom with flat `phase_span_bar()` ribbons!
22. **BAN Raw SVG `<text font-size="...pt">` Inside `mm` ViewBoxes**
    - *Evidence*: Inside `<svg viewBox="0 0 W_mm H_mm">`, CSS `pt` attributes scale by `96/72 = 1.333×` user units (`6pt` renders at ~24 pt height and clips off-canvas!).
    - *Do instead*: ALWAYS use `SciFigCanvas.text(..., size_pt=..., rotate=...)` (which converts `size_pt * 0.352778` mm) or `draw_fitted_text()` for ALL text including rotated vertical labels!
23. **BAN Oversaturated `#FF0000` Lasers, Missing 3D Coordinate Triads, and Hue Bloat in Hardware/MEMS Setups**
    - *Evidence*: Round 3 *IEEE Instrumentation* (`2508.20834`) and *Microsystems & Nanoengineering* (`s41378-021-00327-1`, `hue_perplexity = 1.21`) demonstrated that real hardware/MEMS schematics pair restrained 2-material mineral palettes with crisp 3D `coordinate_triad()`, `fiber_collimator()`, and `opamp_diff()` symbols instead of plain labeled boxes.
24. **BAN CAD Leader Labels Overlapping 3D Isometric Silhouettes**
    - *Evidence*: Grand Loop Epoch C (*Microsystems & Nanoengineering* `s41378-020-00227-w`) revealed that isometric diagonal edges rise higher on the trailing side than rectangular axis-aligned estimates—causing naive interior CAD callouts (`b, t, d`) to graze the 3D frame edge.
    - *Do instead*: Route every CAD dimension leader (`dimension_bar`, `photo_callout_overlay`) completely **outside the outer 3D isometric bounding silhouette** with `>= 2.5 mm` clearance from all slanted polygon vertices.
25. **BAN Squint-Sized `4 pt` Prose Sentences in Chip & Network Architecture Diagrams**
    - *Evidence*: Grand Loop Epoch D unsealed comparisons (*Harmonia* `2602.04595`, *HPIM* `2509.12993`, *UltraScale FPGA* `2512.00038`) revealed that top-venue human architects consistently set core hardware/operator labels at **`5.8–8.0 pt`** by cutting redundant prose taglines and letting iconic visual primitives (`mini_roofline_plot`, ghost-shrunk `memory_cylinder`, `req_badge`, bold 2–4 word block names) carry the narrative.
    - *Do instead*: Never pack 12-word `4.2 pt` explanation footers inside cards; replace prose with a concrete visual cue + bold `5.5–7.5 pt` labels!
26. **BAN Drawing Tensors, Math Operators, and Learned Layers with Identical Plain Rectangles**
    - *Evidence*: Grand Loop Epoch E (*IEEE TPAMI* `2507.04290` MPQ-DMv2 & `2406.05815` Graph SSM; *ICLR* `2607.23466` hpFNO) confirmed that publication-grade neural architecture diagrams immediately separate **data tensors** (`tensor_cube()`), **dimensionality-changing projections/LoRA** (`trapezoid_bottleneck()`), **pure math/spectral ops** (circles `+, σ, ℱ`), and **attention/skip pathways** (`curved_arc_arrow()`).
    - *Do instead*: Assign one shape family per semantic role and hold it strictly invariant across the entire network diagram.
