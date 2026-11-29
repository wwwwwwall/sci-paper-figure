#!/usr/bin/env python3
"""Epoch W — Case W3 (v3.1 Breakthrough: Panoramic MLLM+SAM2 Architecture w/ 3D Tensor Pyramid + FlashAttn + FPN!).
Paper: IEEE TPAMI (2026, 218 cit) — Sa2VA: Marrying SAM2 With MLLM for Dense Grounded Understanding of Images and Videos.
Layout: `layout_top_panorama_bottom_triple` (ZERO 2x2 grid!) + Hybrid 3D Tensor Pyramid + Real FlashAttention & FPN modules.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from svg_fig1_composer import SciFigCanvas
from maxfill_layout import (
    Rect,
    audit_svg_typography,
    draw_bus_label,
    draw_frameless_tag,
    draw_open_panel_header,
    layout_top_panorama_bottom_triple,
    place_graphic_maxfill,
    place_plot_maxfill,
    place_text_maxfill,
)
import canonical_modules as cm
from hybrid_3d_renderer import render_3d_tensor_pyramid
import pub_style
from figure_linter import lint_figure

OUT_DIR = Path(__file__).resolve().parent / "out"


def render_refsav_benchmark(out_png: Path) -> None:
    """Panel c: Ref-SAV Referring Video Object Segmentation (>15% zero-shot gain + full Ref-SAV boost)."""
    pub_style.apply_venue_style("tpami", font_scale=1.34)
    fig, ax = plt.subplots(figsize=(2.75, 1.88), dpi=360)
    fig.patch.set_facecolor("white")

    models = ["LISA", "OMG-\nLLaVA", "VISA", "Sa2VA\n(0-shot)", "Sa2VA\n(Full)"]
    j_f = [28.4, 31.2, 34.8, 51.6, 62.4]
    cols = ["#94A3B8", "#94A3B8", "#5D8BB3", "#1D6F6C", "#C24E2D"]
    x = np.arange(len(models))

    bars = ax.bar(x, j_f, width=0.58, color=cols, edgecolor="#0F172A", lw=0.55, zorder=3)
    for b, v in zip(bars, j_f):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}", ha="center", va="bottom",
                fontsize=7.9, fontweight="bold", color="#0F172A")

    ax.annotate("+16.8%\n0-shot!", xy=(2.90, 60.5), xytext=(1.40, 66.5),
                fontsize=8.2, fontweight="bold", color="#144D4C", ha="center",
                arrowprops=dict(arrowstyle="->", lw=1.0, color="#1D6F6C"))

    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=7.6, fontweight="bold")
    ax.set_ylabel("Ref-SAV J&F (%)", fontsize=8.8, fontweight="bold", labelpad=1.2)
    ax.set_ylim(0, 78)
    ax.tick_params(labelsize=7.8, direction="in", length=2.4, width=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", ls=":", lw=0.45, alpha=0.5)

    fig.subplots_adjust(left=0.22, right=0.98, top=0.94, bottom=0.27)
    fig.savefig(out_png, dpi=360, facecolor="white")
    plt.close(fig)


def render_multibench_comparison(out_png: Path) -> None:
    """Panel d: Multi-benchmark dense grounding & video chat leadership (RefCOCO, MeViS, ReVOS, VideoQA)."""
    pub_style.apply_venue_style("tpami", font_scale=1.34)
    fig, ax = plt.subplots(figsize=(2.85, 1.88), dpi=360)
    fig.patch.set_facecolor("white")

    benches = ["RefCOCO", "MeViS", "ReVOS", "Vid-QA"]
    prev_best = [76.5, 44.5, 50.9, 64.2]
    sa2va = [82.1, 56.4, 58.4, 71.8]
    y = np.arange(len(benches))
    h = 0.34

    ax.barh(y - h / 2, prev_best, height=h, color="#93B4D2", edgecolor="#1B3B5A", lw=0.5, label="Prior SOTA")
    ax.barh(y + h / 2, sa2va, height=h, color="#1D6F6C", edgecolor="#0F172A", lw=0.55, label="Sa2VA (Ours)")
    for yi, vs in zip(y, sa2va):
        ax.text(vs + 1.2, yi + h / 2, f"{vs:.1f}", va="center", ha="left", fontsize=7.9, fontweight="bold", color="#144D4C")

    ax.set_yticks(y)
    ax.set_yticklabels(benches, fontsize=8.2, fontweight="bold")
    ax.set_xlabel("Score (cIoU / J&F / Acc)", fontsize=8.6, fontweight="bold", labelpad=1.2)
    ax.set_xlim(0, 98)
    ax.tick_params(labelsize=7.8, direction="in", length=2.4, width=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=7.6, loc="upper center", bbox_to_anchor=(0.48, 1.16), ncol=2, handletextpad=0.25, columnspacing=0.7)

    fig.subplots_adjust(left=0.28, right=0.98, top=0.86, bottom=0.25)
    fig.savefig(out_png, dpi=360, facecolor="white")
    plt.close(fig)


def draw_capability_matrix(c: SciFigCanvas, r: Rect) -> None:
    """Panel b: Unified capability coverage grid (Sa2VA is the ONLY 1-stage model covering all 5 dense+chat tasks!)."""
    x0, y0, w, h = r.x, r.y, r.w, r.h
    cols = ["Model", "Img", "Vid", "RES", "VOS", "Chat"]
    rows = [
        ("LLaVA-OV", [1, 1, 0, 0, 1], False),
        ("GLaMM", [1, 0, 1, 0, 1], False),
        ("OMG-LLaVA", [1, 0, 1, 0, 1], False),
        ("VISA", [1, 1, 1, 1, 0], False),
        ("Sa2VA", [1, 1, 1, 1, 1], True),
    ]
    n_rows = len(rows) + 1
    rh = (h - 1.5) / n_rows
    col_ws = [w * 0.35] + [w * 0.13] * 5
    col_xs = [x0]
    for cw in col_ws[:-1]:
        col_xs.append(col_xs[-1] + cw)

    # Header bar
    c.raw(f'<line x1="{x0:.2f}" y1="{y0+rh:.2f}" x2="{x0+w:.2f}" y2="{y0+rh:.2f}" stroke="#1B3B5A" stroke-width="0.55"/>')
    for ci, hdr in enumerate(cols):
        place_text_maxfill(c, Rect(col_xs[ci], y0, col_ws[ci], rh - 0.6), hdr, max_pt=9.6, min_pt=8.2, color="#1B3B5A", align="left" if ci == 0 else "center", max_lines=1)

    for ri, (mname, flags, ours) in enumerate(rows):
        ry = y0 + (ri + 1) * rh
        if ours:
            c.raw(f'<rect x="{x0:.2f}" y="{ry+0.4:.2f}" width="{w:.2f}" height="{rh-0.8:.2f}" rx="1.0" fill="#ECF7F6" stroke="#1D6F6C" stroke-width="0.48"/>')
        elif ri % 2 == 1:
            c.raw(f'<rect x="{x0:.2f}" y="{ry+0.4:.2f}" width="{w:.2f}" height="{rh-0.8:.2f}" fill="#F8FAFC"/>')
        place_text_maxfill(c, Rect(col_xs[0] + 0.8, ry + 0.6, col_ws[0] - 1.2, rh - 1.2), mname, max_pt=9.6, min_pt=8.2, color="#144D4C" if ours else "#334155", align="left", max_lines=1)
        for ci, fl in enumerate(flags):
            cx_d = col_xs[ci + 1] + col_ws[ci + 1] * 0.5
            cy_d = ry + rh * 0.5
            if fl:
                col_c = "#1D6F6C" if ours else "#2B5B84"
                c.raw(f'<circle cx="{cx_d:.2f}" cy="{cy_d:.2f}" r="2.2" fill="{col_c}"/>')
                c.raw(f'<polyline points="{cx_d-1.0:.2f},{cy_d:.2f} {cx_d-0.2:.2f},{cy_d+0.9:.2f} {cx_d+1.2:.2f},{cy_d-0.9:.2f}" fill="none" stroke="#FFFFFF" stroke-width="0.55"/>')
            else:
                c.raw(f'<circle cx="{cx_d:.2f}" cy="{cy_d:.2f}" r="1.6" fill="none" stroke="#CBD5E1" stroke-width="0.5"/>')


def draw_sa2va_hero_architecture(c: SciFigCanvas, r: Rect, p_3d_tensor: Path) -> None:
    """Panoramic Top Hero Panel a: 3D Video Tensor Pyramid -> Unified MLLM (FlashAttn) -> [SEG] Token Bridge -> SAM-2 FPN Decoder!"""
    x0, y0, w, h = r.x, r.y, r.w, r.h

    # 3 architectural zones horizontally across panoramic hero:
    # Zone 1 (22%): 3D Phong Video/Image Feature Pyramid
    z1 = Rect(x0 + 0.5, y0 + 1.0, w * 0.215, h - 2.0)
    place_text_maxfill(c, Rect(z1.x, z1.y, z1.w, 6.0), "Video / Image\n3D Feature Stack", max_pt=9.8, min_pt=8.4, color="#1B3B5A", max_lines=2)
    place_plot_maxfill(c, Rect(z1.x, z1.y + 7.0, z1.w, z1.h - 15.0), p_3d_tensor, fill_ratio=0.98)
    place_text_maxfill(c, Rect(z1.x, z1.y2 - 7.0, z1.w, 6.5), "Qwen-VL / InternVL", max_pt=9.4, min_pt=8.4, color="#475569", max_lines=1)

    # Zone 2 (30%): Unified MLLM Shared Token Space (Real `mod_flash_attention_tiled_core`!)
    z2 = Rect(z1.x2 + 14.2, y0 + 1.0, w * 0.295, h - 2.0)
    draw_bus_label(c, (z1.x2 + 0.5, z1.cy), (z2.x - 0.5, z1.cy), "Vis+Txt", color="#1B3B5A", width_mm=0.95, max_pt=9.2, min_pt=8.2, slash_tick=False)
    c.raw(f'<rect x="{z2.x:.2f}" y="{z2.y:.2f}" width="{z2.w:.2f}" height="{z2.h:.2f}" rx="1.6" fill="#EFF5FA" fill-opacity="0.65" stroke="#2B5B84" stroke-width="0.52"/>')
    place_text_maxfill(c, Rect(z2.x + 1.2, z2.y + 0.8, z2.w - 2.4, 6.2), "Unified MLLM (1-Stage)", max_pt=10.2, min_pt=8.4, color="#1B3B5A", max_lines=1)
    place_graphic_maxfill(c, Rect(z2.x + 1.5, z2.y + 7.5, z2.w - 3.0, z2.h - 16.5), *cm.mod_flash_attention_tiled_core(theme="steel", framed=False), fill_ratio=0.98)
    place_text_maxfill(c, Rect(z2.x + 1.2, z2.y2 - 7.8, z2.w - 2.4, 6.8), "Chat + [SEG] Tokens", max_pt=9.8, min_pt=8.4, color="#9C4228", max_lines=1)

    # Bridge Bus: [SEG] Instruction Token from MLLM -> SAM-2 Decoder
    z3 = Rect(z2.x2 + 14.5, y0 + 1.0, w - (z2.x2 + 15.0 - x0), h - 2.0)
    draw_bus_label(c, (z2.x2 + 0.6, z2.cy - 2.0), (z3.x - 0.6, z2.cy - 2.0), "[SEG]", color="#C24E2D", width_mm=1.10, max_pt=10.2, min_pt=8.6, slash_tick=False)
    # Upper bypass chat answer tag
    draw_frameless_tag(c, Rect(z2.x2 + 1.2, z2.cy + 6.5, 12.2, 11.5), "QA\nText", tone="teal", accent_side="top", max_pt=9.2, min_pt=8.4, align="center", max_lines=2)

    # Zone 3 (34%): SAM-2 Spatio-Temporal Memory + Multi-Scale FPN Mask Decoder (`mod_multiscale_conv_fpn_backbone`!)
    c.raw(f'<rect x="{z3.x:.2f}" y="{z3.y:.2f}" width="{z3.w:.2f}" height="{z3.h:.2f}" rx="1.6" fill="#ECF7F6" fill-opacity="0.65" stroke="#1D6F6C" stroke-width="0.52"/>')
    place_text_maxfill(c, Rect(z3.x + 1.2, z3.y + 0.8, z3.w - 2.4, 6.2), "SAM-2 Memory & Mask FPN", max_pt=10.2, min_pt=8.4, color="#144D4C", max_lines=1)
    place_graphic_maxfill(c, Rect(z3.x + 1.5, z3.y + 7.5, z3.w - 3.0, z3.h - 16.5), *cm.mod_multiscale_conv_fpn_backbone(theme="teal", framed=False), fill_ratio=0.98)
    place_text_maxfill(c, Rect(z3.x + 1.2, z3.y2 - 7.8, z3.w - 2.4, 6.8), "Dense Video Masks (t → t+k)", max_pt=9.6, min_pt=8.4, color="#144D4C", max_lines=1)


def build() -> Path:
    c = SciFigCanvas(width_mm=183.0, height_mm=114.0, venue="tpami")
    page = Rect(2.0, 1.8, 179.0, 110.4)
    # TOP PANORAMIC HERO + UNEQUAL BOTTOM TRIPLE (Zero 2x2 template!)
    panels = layout_top_panorama_bottom_triple(page, top_ratio=0.54, bot_ratios=(0.35, 0.32, 0.33), gap_x=3.0, gap_y=3.2)

    hy = panels["a"].y2 + 1.6
    c.raw(f'<line x1="2.2" y1="{hy:.2f}" x2="180.8" y2="{hy:.2f}" stroke="#E2E8F0" stroke-width="0.30"/>')

    with tempfile.TemporaryDirectory() as td:
        p_3d = Path(td) / "w3_3d_tensor.png"
        p_ref = Path(td) / "w3_refsav.png"
        p_multi = Path(td) / "w3_multi.png"
        render_3d_tensor_pyramid(p_3d, stages=[
            (0.55, 3.2, 3.2, "#8CB0D0"),
            (0.95, 2.5, 2.5, "#4F81AD"),
            (1.35, 1.8, 1.8, "#1D6F6C"),
            (1.05, 2.3, 2.3, "#D26E43"),
        ], figsize=(3.4, 1.9))
        render_refsav_benchmark(p_ref)
        render_multibench_comparison(p_multi)

        ba = draw_open_panel_header(c, panels["a"], "a", "Sa2VA: Marrying MLLM & SAM-2 via shared [SEG] token space", header_h=6.8, letter_pt=11.5, title_pt=10.2, tone="blue")
        draw_sa2va_hero_architecture(c, ba, p_3d)

        bb = draw_open_panel_header(c, panels["b"], "b", "Unified task coverage", header_h=6.6, letter_pt=11.5, title_pt=9.8, tone="teal")
        draw_capability_matrix(c, bb)

        bc = draw_open_panel_header(c, panels["c"], "c", "Ref-SAV video grounding", header_h=6.6, letter_pt=11.5, title_pt=9.8, tone="vermilion")
        place_plot_maxfill(c, bc.inset(0.1, 0.1), p_ref)

        bd = draw_open_panel_header(c, panels["d"], "d", "Multi-benchmark SOTA", header_h=6.6, letter_pt=11.5, title_pt=9.8, tone="blue")
        place_plot_maxfill(c, bd.inset(0.1, 0.1), p_multi)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_base = OUT_DIR / "gl_w3_sa2va_sam2_mllm"
    c.render(out_base, dpi=300)
    return out_base.with_suffix(".png")


if __name__ == "__main__":
    png = build()
    typo = audit_svg_typography(png.with_suffix(".svg"))
    res = lint_figure(png, venue="tpami", role="fig1")
    print(f"W3 (v3.1 Panoramic 3D+FlashAttn+FPN): {res['verdict']} ({res['score']}/100) | SVG typo={typo}")
    for g in res["checks"]:
        if g["status"] != "PASS":
            print(" ", g)
