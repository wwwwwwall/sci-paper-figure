# Changelog

All notable changes to `sci-paper-figure` are documented in this file.

## [3.1.0] — 2026-11-29 (Chip & Network Architecture Breakthrough + Open-Source Release)
### Added
- **5 Asymmetric Editorial Hero Grid Layouts** in `scripts/maxfill_layout.py` (`layout_hero_left_stack_right`, `layout_top_panorama_bottom_triple`, `layout_hero_top_asymmetric_bottom`, `layout_mosaic_nature_5panel`, `layout_triple_column_center_hero`) to eliminate repetitive 2×2 layouts.
- **3 Frameless Text–Diagram Interleaving Primitives**: `draw_leader_callout` (auto perimeter side attachment, zero text crossings), `draw_bus_label` (VLSI multi-bit slash-tick buses), and `draw_frameless_tag`.
- **Procedural 3D Phong Hybrid Renderer (`scripts/hybrid_3d_renderer.py`)**: exact back-to-front orthographic isometric 3D engine (`Iso3DScene`) with ready-to-use renderers for 2.5D/3D Chiplet+HBM3E Interposers, 3D GAA Nanosheet Transistors, 3D Multi-Channel Neural Tensor Pyramids, Silicon Die Thermal Floorplans, and Attention Sparsity Matrices.
- **8 High-Density Real-Structure Chip & Neural Canonical Modules** in `scripts/canonical_modules.py` (53 → **61 modules**): `mod_6t_sram_cim_cell`, `mod_noc_5port_router`, `mod_systolic_pe_array`, `mod_pll_serdes_analog_frontend`, `mod_flash_attention_tiled_core`, `mod_dit_adaln_transformer_block`, `mod_multiscale_conv_fpn_backbone`, and `mod_moe_sparse_router_block`.
- **Cross-Platform Portability & Packaging**: automatic Chrome/Chromium/Edge/Ghostscript/pdftoppm/rsvg discovery across macOS, Linux, Windows, and CI; dynamic Matplotlib TrueType font fallbacks; `pyproject.toml`, `sci-fig-lint` CLI entrypoint, GitHub Actions CI, MIT License, and bilingual `README.md` / `README_CN.md`.
- Validated on 6 additional zero-peek blind papers (Epoch V Chip Architecture + Epoch W Network Architecture, pushing cumulative verified blind papers from **72 → 78**).

## [3.0.0] — 2026-11-28 (Colab A100 Neural Perceptual Calibration & Gate 11 Big-Font Enforcement)
### Added
- **Gate 11 (`svg_large_typography`)** in `scripts/figure_linter.py` mechanically blocking tiny `< 7.0 pt` ant-print SVG regressions.
- **Open-Canvas v2.1 (`draw_open_panel_header`, `draw_text_box_maxfill`, `place_plot_maxfill`, `audit_svg_typography`)** calibrated via NVIDIA A100 `OpenCLIP ViT-L-14 + DINOv2-Large + Qwen2.5-VL-7B` ablation (boosting `Venue_sim` from `0.604 → 0.770` by removing heavy outer PowerPoint cards).
- Expanded canonical module library from 41 → 53 frameless open-canvas modules and bundled `resources/neural_style_probe.npz` & `resources/colab_gpu_benchmarks.json`.

## [2.0.0] — 2026-11-26 (Two-Layer Max-Fill Auto-Packing & 41 Canonical Modules)
### Added
- `scripts/maxfill_layout.py` descending max-font + balanced `Enter` multi-line wrap solver + 98% auto-scaled graphic packing.
- `scripts/canonical_modules.py` palette-swappable architecture module library distilled across 60 blind adversarial papers.

## [1.0.0] — 2026-11-25 (Initial Empirical Corpus & Zero-AI-Slop Pipeline)
### Added
- Empirical visual forensics across 1,590 published top-venue figures and 120 VLM dissections.
- `scripts/svg_fig1_composer.py`, `scripts/pub_style.py`, `scripts/figure_linter.py`, `scripts/layout_autofit.py`, and 5 design reference manuals.
