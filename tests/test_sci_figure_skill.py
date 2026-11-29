#!/usr/bin/env python3
"""Portable end-to-end test suite for `sci-paper-figure` v3.1."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))


def test_skill_manifest_and_relative_links() -> None:
    skill_md = REPO_ROOT / "SKILL.md"
    assert skill_md.exists(), "Missing root SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---\nname: sci-paper-figure\n")
    links = re.findall(r"\]\(\./([^)]+)\)", text)
    assert len(links) >= 10
    for rel in links:
        assert (REPO_ROOT / rel).exists(), f"Broken link in SKILL.md: ./{rel}"


def test_empirical_resources_and_gallery_pass() -> None:
    import numpy as np
    from figure_linter import lint_figure

    res_dir = REPO_ROOT / "resources"
    palettes = json.loads((res_dir / "empirical_palettes.json").read_text(encoding="utf-8"))
    benchmarks = json.loads((res_dir / "venue_benchmarks.json").read_text(encoding="utf-8"))
    colab = json.loads((res_dir / "colab_gpu_benchmarks.json").read_text(encoding="utf-8"))
    probe = np.load(res_dir / "neural_style_probe.npz", allow_pickle=True)

    assert "curated_working_palettes" in palettes and len(palettes["curated_working_palettes"]) >= 4
    assert len(benchmarks) >= 3
    assert colab["probe_cv_roc_auc"] >= 0.99
    assert len(probe.files) >= 3

    # Verify our flagship v3.1 gallery renders pass empirical linter cleanly
    gallery = REPO_ROOT / "assets" / "gallery"
    for fname, venue in [
        ("chip_dualfin_qd_hero.png", "nature"),
        ("chip_cqd_roic_hero.png", "nature"),
        ("net_sa2va_mllm_sam2.png", "tpami"),
    ]:
        p = gallery / fname
        assert p.exists()
        rep = lint_figure(p, venue=venue, role="fig1", check_svg_typography=False)
        assert rep["verdict"] == "PASS" and rep["score"] >= 94.0


def test_linter_rejects_ai_slop_and_rainbow_ppt(tmp_path: Path) -> None:
    from figure_linter import lint_figure

    # 1. Cyberpunk neon AI slop
    slop = Image.new("RGB", (1400, 900), (14, 18, 42))
    dr = ImageDraw.Draw(slop)
    dr.rectangle([60, 60, 420, 320], fill=(0, 255, 255), outline=(255, 0, 255), width=8)
    dr.rectangle([480, 120, 900, 420], fill=(255, 0, 180), outline=(0, 255, 100), width=8)
    dr.rectangle([100, 440, 1280, 820], fill=(0, 110, 255), outline=(255, 255, 0), width=8)
    p1 = tmp_path / "ai_slop.png"
    slop.save(p1)
    r1 = lint_figure(p1, venue="nature", role="fig1")
    assert r1["verdict"] == "FAIL" and r1["score"] < 50.0

    # 2. Rainbow PowerPoint diagram on white
    ppt = Image.new("RGB", (1400, 900), (255, 255, 255))
    dr2 = ImageDraw.Draw(ppt)
    for i, c in enumerate([(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]):
        x0, y0 = 40 + (i % 3) * 440, 60 + (i // 3) * 410
        dr2.rectangle([x0, y0, x0 + 400, y0 + 360], fill=c, outline=(0, 0, 0), width=6)
    p2 = tmp_path / "rainbow_ppt.png"
    ppt.save(p2)
    r2 = lint_figure(p2, venue="nature", role="fig1")
    assert r2["verdict"] == "FAIL" and r2["score"] < 50.0


def test_svg_composer_rich_text_and_render(tmp_path: Path) -> None:
    from svg_fig1_composer import SciFigCanvas

    c = SciFigCanvas.for_venue("nature", cols="single", height_mm=55.0)
    c.panel_label("a", 2.0, 5.0)
    c.module_box(8.0, 10.0, 35.0, 16.0, "LNA", "Noise = 1.8 nV·Hz^{-1/2}", tone="blue")
    c.module_box(50.0, 10.0, 32.0, 16.0, "ADC", "ΔV_{th} · 16 b", tone="teal")
    c.wire([(43.0, 18.0), (49.8, 18.0)], color="#2B5B84")
    out = c.render(tmp_path / "mini_fig", dpi=200)
    for k in ("svg", "pdf", "png"):
        assert Path(out[k]).exists() and Path(out[k]).stat().st_size > 1000
    svg_txt = Path(out["svg"]).read_text(encoding="utf-8")
    assert "<tspan" in svg_txt and "-1/2" in svg_txt and "th" in svg_txt


def test_layout_autofit_descending_max_font() -> None:
    from layout_autofit import Box, solve_max_fit_text

    pt_big, _ = solve_max_fit_text("Squeezed Frequency Supermodes", 42.0, 14.0, max_pt=10.0, min_pt=5.0)
    pt_small, lines_small = solve_max_fit_text("Squeezed Frequency Supermodes", 20.0, 10.0, max_pt=10.0, min_pt=4.5)
    assert pt_big > pt_small
    assert len(lines_small) >= 2
    b = Box(0, 0, 100, 50)
    cols = b.hstack([1, 2, 1], gap=2.0)
    assert len(cols) == 3 and abs(cols[-1].x2 - 100.0) < 1e-6


def test_engineering_primitives_render(tmp_path: Path) -> None:
    from svg_fig1_composer import SciFigCanvas

    c = SciFigCanvas(width_mm=140.0, height_mm=70.0, venue="tpami")
    p_slab = c.isometric_slab_stack(18.0, 24.0, label="DPU")
    assert len(p_slab) == 2
    c.imaging_beam_to_ccd(35.0, 24.0, 62.0, 24.0, label="CCD")
    c.coordinate_triad(80.0, 20.0)
    c.fiber_collimator(105.0, 20.0, label="D_{1}")
    c.opamp_diff(125.0, 20.0, label="BPD")
    tip = c.curly_brace(20.0, 40.0, 20.0, 54.0, depth=2.8, side="left")
    assert tip[0] < 20.0
    c.phase_span_bar(10.0, 58.0, 120.0, 5.5, "Logic Circuit Design & Compiling", tone="teal")
    c.text(135.0, 45.0, "Rotated Label", size_pt=5.5, rotate=90.0)
    h_url = c.add_hatch_pattern("h_test")
    c.raw(f'<rect x="10" y="38" width="8" height="8" fill="{h_url}" stroke="#64748B" stroke-width="0.25"/>')
    c.rf_frontend_glyph("pa", 45.0, 44.0, label="PA")
    c.rf_frontend_glyph("mixer", 60.0, 44.0, label="Mix")
    c.rf_frontend_glyph("antenna", 72.0, 44.0, label="TX")
    c.tia_stage(98.0, 44.0, label="TIA")
    out = c.render(tmp_path / "r23_prims", dpi=200)
    for k in ("svg", "pdf", "png"):
        assert Path(out[k]).exists() and Path(out[k]).stat().st_size > 1500
    svg_txt = Path(out["svg"]).read_text(encoding="utf-8")
    assert "rotate(90.0" in svg_txt and 'pt"' not in svg_txt and 'id="h_test"' in svg_txt


def test_pub_style_data_helpers(tmp_path: Path) -> None:
    import matplotlib.pyplot as plt
    import numpy as np
    from pub_style import (
        add_horizon_ladder,
        add_target_crosshair,
        apply_venue_style,
        plot_regime_bands,
        plot_rl_trajectory_with_milestone,
        save_pub_figure,
    )

    apply_venue_style("science")
    fig, ax = plt.subplots(figsize=(4.0, 3.0))
    ax.plot([1, 10, 100], [100, 10, 1])
    ax.set_xscale("log")
    ax.set_yscale("log")
    plot_regime_bands(ax, [(20, 80, "Regime A", "#24527A")], axis="y")
    add_target_crosshair(ax, 10.0, 10.0, label="Target")
    add_horizon_ladder(ax, [(10.0, "Bound", "10.0", "#C24E2D", True)])
    out = save_pub_figure(fig, tmp_path / "pub_helpers", dpi=200)
    plt.close(fig)
    assert Path(out["png"]).exists() and Path(out["pdf"]).exists()

    fig2, ax2 = plt.subplots(figsize=(4.0, 2.5))
    xs = np.linspace(0, 1000, 30)
    plot_rl_trajectory_with_milestone(ax2, xs, np.sqrt(xs), np.full_like(xs, 2.0), milestone_band=(300, 450), milestone_text="Milestone")
    plt.close(fig2)


def test_frontier_chip_and_net_primitives(tmp_path: Path) -> None:
    from svg_fig1_composer import SciFigCanvas

    photo = Image.new("RGB", (240, 160), (218, 224, 232))
    dr = ImageDraw.Draw(photo)
    dr.rectangle([40, 30, 200, 130], fill=(70, 95, 120))
    photo_p = tmp_path / "lab_setup.png"
    photo.save(photo_p)

    c = SciFigCanvas(width_mm=160.0, height_mm=80.0, venue="nature")
    c.hub_boundary_frame(6.0, 8.0, 62.0, 42.0, title="Core Hub", tone="teal", dashed=True)
    w_strip = c.param_tuple_strip(
        10.0, 58.0,
        [("x", "Pos."), ("c", "Color"), ("q", "Rot."), ("s", "Scale"), ("σ", "Opac.")],
        cell_w=10.5, tone="blue", title="3D Gaussian Tuple",
    )
    assert abs(w_strip - 52.5) < 1e-6
    c.photo_callout_overlay(
        82.0, 14.0, 48.0, 32.0, photo_p,
        callouts=[(0.25, 0.45, 76.0, 20.0, "Stage A", "end"), (0.75, 0.55, 136.0, 38.0, "Stage B", "start")],
    )
    c.memory_cylinder(134.0, 56.0, 16.0, 16.0, label="KV", tone="teal", ghost_h=24.0, shrink_label="↓67%")
    c.tensor_cube(70.0, 54.0, 16.0, 16.0, grid=(4, 4), tone="blue", highlight_cells=[(0, 1)], label="U")
    c.trapezoid_bottleneck(94.0, 54.0, 16.0, 16.0, narrow_side="right", label="Enc", tone="amber")
    c.curved_arc_arrow(78.0, 52.0, 102.0, 52.0, bulge=-5.0, color="#24527A", label="Skip")
    out = c.render(tmp_path / "frontier_prims", dpi=180)
    for k in ("svg", "pdf", "png"):
        assert Path(out[k]).exists() and Path(out[k]).stat().st_size > 2000


def test_maxfill_descending_font_and_gate11_typography(tmp_path: Path) -> None:
    from figure_linter import lint_figure
    from maxfill_layout import Rect, audit_svg_typography, draw_text_box_maxfill, solve_descending_max_font
    from svg_fig1_composer import SciFigCanvas

    fit = solve_descending_max_font("Non-Salient Channel Filter", 40.0, 22.0, max_pt=20.0, min_pt=5.0, max_lines=3)
    assert fit.size_pt >= 12.0 and len(fit.lines) >= 2

    fit_nl = solve_descending_max_font("Line One\nLine Two", 50.0, 16.0, max_pt=14.0, max_lines=2)
    assert fit_nl.lines == ["Line One", "Line Two"]

    # Gate 11 MUST FAIL on 5.4pt tiny ant-print
    c_tiny = SciFigCanvas(width_mm=150.0, height_mm=70.0, venue="nature")
    for i in range(6):
        c_tiny.text(20.0 + i * 20.0, 35.0, f"Tiny {i}", size_pt=5.4, color="#0F172A")
    out_tiny = c_tiny.render(tmp_path / "tiny_font", dpi=150)
    rep_tiny = lint_figure(out_tiny["png"], venue="nature", role="fig1")
    g_tiny = [g for g in rep_tiny["checks"] if g["gate"] == "svg_large_typography"][0]
    assert g_tiny["status"] == "FAIL"

    # Gate 11 MUST PASS on Max-Fill Big-Font
    c_big = SciFigCanvas(width_mm=150.0, height_mm=70.0, venue="nature")
    boxes = Rect(4.0, 4.0, 142.0, 62.0).hsplit([1.0, 1.0, 1.0], gap=4.0)
    for b, lbl, tn in zip(boxes, ["Stage A\nEncoder", "Stage B\nAttention", "Stage C\nReadout"], ["blue", "teal", "amber"]):
        draw_text_box_maxfill(c_big, b, lbl, tone=tn, max_pt=18.0, min_pt=8.5, max_lines=2)
    out_big = c_big.render(tmp_path / "big_font", dpi=150)
    typo = audit_svg_typography(out_big["svg"])
    assert typo["median_pt"] >= 9.0
    rep_big = lint_figure(out_big["png"], venue="nature", role="fig1")
    g_big = [g for g in rep_big["checks"] if g["gate"] == "svg_large_typography"][0]
    assert g_big["status"] == "PASS"


def test_v31_asymmetric_hero_layouts_and_frameless_callouts(tmp_path: Path) -> None:
    from maxfill_layout import (
        Rect,
        audit_svg_typography,
        draw_bus_label,
        draw_frameless_tag,
        draw_leader_callout,
        draw_open_panel_header,
        layout_hero_left_stack_right,
        layout_hero_top_asymmetric_bottom,
        layout_mosaic_nature_5panel,
        layout_top_panorama_bottom_triple,
        layout_triple_column_center_hero,
    )
    from svg_fig1_composer import SciFigCanvas

    page = Rect(2.0, 2.0, 179.0, 110.0)
    for fn, expected_keys in [
        (lambda: layout_hero_left_stack_right(page, hero_ratio=0.55, n_right=3), {"a", "b", "c", "d"}),
        (lambda: layout_top_panorama_bottom_triple(page), {"a", "b", "c", "d"}),
        (lambda: layout_hero_top_asymmetric_bottom(page), {"a", "b", "c"}),
        (lambda: layout_mosaic_nature_5panel(page), {"a", "b", "c", "d", "e"}),
        (lambda: layout_triple_column_center_hero(page), {"a", "b", "c", "d", "e"}),
    ]:
        layout = fn()
        assert set(layout.keys()) == expected_keys
        for r in layout.values():
            assert r.w > 10.0 and r.h > 10.0

    c = SciFigCanvas(width_mm=183.0, height_mm=100.0, venue="nature")
    p = layout_hero_left_stack_right(Rect(2.0, 2.0, 179.0, 96.0), hero_ratio=0.55, n_right=2)
    ba = draw_open_panel_header(c, p["a"], "a", "Asymmetric Hero", tone="blue")
    draw_leader_callout(c, (ba.cx, ba.cy), Rect(ba.x + 2.0, ba.y + 2.0, 42.0, 12.0), "3D Fin\nCallout", attach="auto")
    draw_bus_label(c, (ba.x + 8.0, ba.y2 - 12.0), (ba.x2 - 8.0, ba.y2 - 12.0), "256-bit NoC Bus")
    bb = draw_open_panel_header(c, p["b"], "b", "Frameless Tag", tone="teal")
    draw_frameless_tag(c, bb.inset(2.0, 4.0), "Left-bar editorial tag\nNo clunky box!", tone="teal", accent_side="left")
    out = c.render(tmp_path / "v31_asymmetric", dpi=180)
    typo = audit_svg_typography(out["svg"])
    assert typo["median_pt"] >= 8.5


def test_v31_61_high_density_chip_and_network_modules() -> None:
    import canonical_modules as cm

    all_mods = [k for k in dir(cm) if k.startswith("mod_")]
    assert len(all_mods) >= 61, f"Expected >= 61 canonical modules, got {len(all_mods)}"

    for name in all_mods:
        fn = getattr(cm, name)
        # Call with default args to guarantee every single module in the 61-module library executes cleanly!
        w_m, h_m, frag = fn()
        assert w_m > 0 and h_m > 0 and "<" in frag, f"Invalid module output for {name}"


def test_v31_hybrid_3d_phong_renderer(tmp_path: Path) -> None:
    import hybrid_3d_renderer as h3d

    outputs = [
        h3d.render_3d_chiplet_interposer(tmp_path / "chiplet.png", dpi=160),
        h3d.render_3d_gaa_transistor(tmp_path / "gaa.png", dpi=160),
        h3d.render_3d_tensor_pyramid(tmp_path / "tensor.png", dpi=160),
        h3d.render_die_micrograph_floorplan(tmp_path / "die.png", dpi=160),
        h3d.render_attention_matrix_panel(tmp_path / "attn.png", dpi=160),
    ]
    for p in outputs:
        assert p.exists() and p.stat().st_size > 5000
        im = Image.open(p)
        assert im.width >= 300 and im.height >= 200
