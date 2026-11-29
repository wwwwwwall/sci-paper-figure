#!/usr/bin/env python3
"""
Canonical Top-Venue Architecture Module Library (`canonical_modules.py`) — "他山之石可以攻玉".

Provides battle-tested, authentic visual modules distilled directly from classic CVPR / IEEE TPAMI /
ICLR / Nature Electronics / ISSCC papers (3D Conv feature slabs, ResNet bottleneck, Multi-Head
Self-Attention, UNet hourglass, 3D gridded weight/feature cubes with SVD Top-r slicing, Channel
Salience bars, Temporal FIFO queues, SRAM-PIM macros, Mixed-Precision MAC arrays).

Every module supports 1-parameter editorial palette retinting (`theme=...`) and returns
`(nat_w, nat_h, svg_inner)` for direct auto-max-fill scaling via `maxfill_layout.place_graphic_maxfill()`.
"""

from __future__ import annotations

from typing import Sequence

THEMES: dict[str, dict[str, str]] = {
    "steel": {
        "dark": "#1E4668",
        "mid": "#4F81AD",
        "light": "#DCE9F4",
        "pale": "#EFF5FA",
        "accent": "#C24E2D",
        "accent_light": "#FBECE8",
        "ink": "#0F172A",
    },
    "teal": {
        "dark": "#1C5A58",
        "mid": "#3B9490",
        "light": "#CFEAE7",
        "pale": "#ECF7F6",
        "accent": "#B87A1E",
        "accent_light": "#F8EFE0",
        "ink": "#0F172A",
    },
    "terracotta": {
        "dark": "#8F3118",
        "mid": "#C2593B",
        "light": "#F4D9D0",
        "pale": "#FCF1ED",
        "accent": "#24527A",
        "accent_light": "#E6EFF7",
        "ink": "#0F172A",
    },
    "amber": {
        "dark": "#7A4F0E",
        "mid": "#C28B2C",
        "light": "#F5E7CC",
        "pale": "#FCF7EC",
        "accent": "#2A7F7D",
        "accent_light": "#E5F4F2",
        "ink": "#0F172A",
    },
    "slate": {
        "dark": "#334155",
        "mid": "#64748B",
        "light": "#E2E8F0",
        "pale": "#F8FAFC",
        "accent": "#24527A",
        "accent_light": "#E6EFF7",
        "ink": "#0F172A",
    },
    "plum": {
        "dark": "#523B6E",
        "mid": "#8264A6",
        "light": "#E7DFF2",
        "pale": "#F5F1FA",
        "accent": "#2A7F7D",
        "accent_light": "#E5F4F2",
        "ink": "#0F172A",
    },
}


def _t(theme: str) -> dict[str, str]:
    return THEMES.get(theme, THEMES["steel"])


def _iso_slab(x: float, y: float, w: float, h: float, dx: float, dy: float, fill_front: str, fill_top: str, fill_side: str, stroke: str, sw: float = 0.9) -> str:
    """Crisp orthographic 3D tensor slab (front face + top bevel + right depth bevel)."""
    top = f"{x:.2f},{y:.2f} {x+dx:.2f},{y-dy:.2f} {x+w+dx:.2f},{y-dy:.2f} {x+w:.2f},{y:.2f}"
    side = f"{x+w:.2f},{y:.2f} {x+w+dx:.2f},{y-dy:.2f} {x+w+dx:.2f},{y+h-dy:.2f} {x+w:.2f},{y+h:.2f}"
    return (
        f'<polygon points="{top}" fill="{fill_top}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
        f'<polygon points="{side}" fill="{fill_side}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill_front}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    )


def mod_conv3d_block(theme: str = "steel", kernel_label: str = "3×3") -> tuple[float, float, str]:
    """Canonical CVPR/TPAMI 3D Convolution module: multi-channel input feature slab -> 3D kernel receptive field -> output slab."""
    c = _t(theme)
    parts: list[str] = []
    # Input 3D multi-channel feature tensor (left, taller & thicker)
    parts.append(_iso_slab(4, 18, 22, 54, 14, 10, c["light"], c["pale"], c["mid"], c["dark"], sw=1.1))
    # Subtle spatial feature grid on front face of input tensor
    for i in range(1, 4):
        parts.append(f'<line x1="{4+i*5.5:.1f}" y1="18" x2="{4+i*5.5:.1f}" y2="72" stroke="{c["dark"]}" stroke-width="0.45" stroke-opacity="0.35"/>')
    for j in range(1, 6):
        parts.append(f'<line x1="4" y1="{18+j*9.0:.1f}" x2="26" y2="{18+j*9.0:.1f}" stroke="{c["dark"]}" stroke-width="0.45" stroke-opacity="0.35"/>')
    # Receptive-field 3x3 patch highlighted on input tensor in accent hue
    rx, ry, rw, rh = 9.5, 27.0, 11.0, 18.0
    parts.append(_iso_slab(rx, ry, rw, rh, 14, 10, c["accent_light"], c["accent_light"], c["accent"], c["accent"], sw=1.0))

    # Output 3D feature map tensor (right, deeper channels & compact spatial H'xW')
    ox, oy, ow, oh, odx, ody = 66, 26, 20, 40, 22, 12
    parts.append(_iso_slab(ox, oy, ow, oh, odx, ody, c["light"], c["pale"], c["mid"], c["dark"], sw=1.1))
    # Output target voxel on right tensor
    vx, vy, vw, vh = ox + 5.5, oy + 11.0, 5.5, 7.5
    parts.append(f'<rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="{c["accent"]}" stroke="{c["dark"]}" stroke-width="0.8"/>')

    # Translucent 3D convolution projection frustum connecting 3x3 receptive field -> output voxel!
    parts.append(
        f'<polygon points="{rx+rw:.1f},{ry:.1f} {vx:.1f},{vy:.1f} {vx:.1f},{vy+vh:.1f} {rx+rw:.1f},{ry+rh:.1f}" '
        f'fill="{c["accent"]}" fill-opacity="0.16" stroke="none"/>'
        f'<line x1="{rx+rw:.1f}" y1="{ry:.1f}" x2="{vx:.1f}" y2="{vy:.1f}" stroke="{c["accent"]}" stroke-width="0.95" stroke-dasharray="2.4,1.6"/>'
        f'<line x1="{rx+rw:.1f}" y1="{ry+rh:.1f}" x2="{vx:.1f}" y2="{vy+vh:.1f}" stroke="{c["accent"]}" stroke-width="0.95" stroke-dasharray="2.4,1.6"/>'
        f'<line x1="{rx+rw+14:.1f}" y1="{ry-10:.1f}" x2="{vx+vw:.1f}" y2="{vy:.1f}" stroke="{c["accent"]}" stroke-width="0.80" stroke-dasharray="2.0,1.5" stroke-opacity="0.75"/>'
    )
    # Crisp kernel badge floating cleanly in the projection cone
    parts.append(
        f'<rect x="42.5" y="34.5" width="17.0" height="10.5" rx="2.0" fill="#FFFFFF" stroke="{c["accent"]}" stroke-width="1.0"/>'
        f'<text x="51.0" y="42.2" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["accent"]}" text-anchor="middle">{kernel_label}</text>'
    )
    # Dimension labels (H×W×C -> H'×W'×C')
    parts.append(
        f'<text x="19" y="81" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">H×W×C</text>'
        f'<text x="84" y="76" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">H′×W′×C′</text>'
    )
    return (112.0, 84.0, "".join(parts))


def mod_residual_bottleneck(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical ResNet / ConvNeXt Residual Bottleneck: 1×1 Reduce -> 3×3 DWConv -> 1×1 Expand + Curved Identity Skip -> ⊕."""
    c = _t(theme)
    parts: list[str] = []
    # Main spine y = 44
    # 3 vertical 3D-beveled conv blocks of bottleneck width (wide -> narrow -> wide)
    blocks = [
        (14, 24, 18, 40, "1×1", c["light"]),
        (44, 30, 18, 28, "3×3", c["mid"]),
        (74, 24, 18, 40, "1×1", c["light"]),
    ]
    # Input arrow -> block 1 -> block 2 -> block 3 -> sum circle -> output arrow
    parts.append(
        f'<line x1="2" y1="44" x2="14" y2="44" stroke="{c["dark"]}" stroke-width="1.4"/>'
        f'<line x1="32" y1="44" x2="44" y2="44" stroke="{c["dark"]}" stroke-width="1.4"/>'
        f'<line x1="62" y1="44" x2="74" y2="44" stroke="{c["dark"]}" stroke-width="1.4"/>'
        f'<line x1="92" y1="44" x2="103" y2="44" stroke="{c["dark"]}" stroke-width="1.4"/>'
        f'<line x1="115" y1="44" x2="124" y2="44" stroke="{c["dark"]}" stroke-width="1.4"/>'
        f'<polygon points="124,44 119,41 119,47" fill="{c["dark"]}"/>'
    )
    for bx, by, bw, bh, lbl, fill in blocks:
        parts.append(_iso_slab(bx, by, bw, bh, 4.5, 3.5, fill, c["pale"], c["dark"], c["dark"], sw=1.0))
        tc = "#FFFFFF" if fill == c["mid"] else c["dark"]
        parts.append(f'<text x="{bx+bw*0.5:.1f}" y="{by+bh*0.5+3.0:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="8.2" font-weight="700" fill="{tc}" text-anchor="middle">{lbl}</text>')
    # Curved top identity skip connection arcing over all 3 blocks into ⊕!
    parts.append(
        f'<circle cx="8" cy="44" r="2.2" fill="{c["accent"]}"/>'
        f'<path d="M 8 44 C 8 6, 109 6, 109 36" fill="none" stroke="{c["accent"]}" stroke-width="1.6"/>'
        f'<polygon points="109,38 106,32 112,32" fill="{c["accent"]}"/>'
        f'<text x="58" y="12" font-family="Helvetica, Arial, sans-serif" font-size="7.4" font-weight="700" fill="{c["accent"]}" text-anchor="middle">Identity Skip (+ x)</text>'
    )
    # Summation circle ⊕
    parts.append(
        f'<circle cx="109" cy="44" r="6.0" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.3"/>'
        f'<line x1="105.5" y1="44" x2="112.5" y2="44" stroke="{c["dark"]}" stroke-width="1.4"/>'
        f'<line x1="109" y1="40.5" x2="109" y2="47.5" stroke="{c["dark"]}" stroke-width="1.4"/>'
    )
    return (126.0, 68.0, "".join(parts))


def mod_mhsa_transformer(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Multi-Head Self-Attention (Q, K, V -> QK^T Attention Heatmap -> Softmax -> ×V -> Out)."""
    c = _t(theme)
    parts: list[str] = []
    # Left: Q, K, V 3D token projection slabs stacked vertically
    qkv = [("Q", 8, c["mid"], "#FFFFFF"), ("K", 36, c["light"], c["dark"]), ("V", 64, c["accent_light"], c["accent"])]
    for lbl, qy, qf, qtc in qkv:
        parts.append(_iso_slab(4, qy, 18, 18, 5, 4, qf, c["pale"], c["dark"], c["dark"], sw=1.0))
        parts.append(f'<text x="13" y="{qy+12.2:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="9.0" font-weight="700" fill="{qtc}" text-anchor="middle" font-style="italic">{lbl}</text>')

    # Center-Top: Attention Matrix Heatmap (Softmax(QK^T / sqrt(d))) — 4x4 iconic shaded grid!
    ax, ay, cell = 42, 12, 8.5
    parts.append(f'<rect x="{ax-1.5}" y="{ay-1.5}" width="{cell*4+3}" height="{cell*4+3}" rx="2.0" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>')
    weights = [
        [0.92, 0.35, 0.14, 0.22],
        [0.28, 0.88, 0.48, 0.16],
        [0.12, 0.42, 0.90, 0.38],
        [0.20, 0.18, 0.34, 0.86],
    ]
    for r in range(4):
        for col_i in range(4):
            parts.append(
                f'<rect x="{ax+col_i*cell:.1f}" y="{ay+r*cell:.1f}" width="{cell-0.8:.1f}" height="{cell-0.8:.1f}" '
                f'fill="{c["mid"]}" fill-opacity="{weights[r][col_i]:.2f}" stroke="none"/>'
            )
    parts.append(f'<text x="{ax+cell*1.85:.1f}" y="{ay+cell*4+10.0:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Softmax(QKᵀ/√d)</text>')

    # Wires Q & K -> Attention Matrix
    parts.append(
        f'<path d="M 27 17 H 40.5" fill="none" stroke="{c["dark"]}" stroke-width="1.25"/>'
        f'<polygon points="40.5,17 36,14.5 36,19.5" fill="{c["dark"]}"/>'
        f'<path d="M 27 45 H 34 V 32 H 40.5" fill="none" stroke="{c["dark"]}" stroke-width="1.25"/>'
        f'<polygon points="40.5,32 36,29.5 36,34.5" fill="{c["dark"]}"/>'
    )

    # Right: Multiplication node ⊗ merging Attention Map × V -> Output Head Slab
    mx, my = 94, 58
    parts.append(
        f'<path d="M {ax+cell*4+1.5:.1f} 29 H {mx} V {my-7}" fill="none" stroke="{c["dark"]}" stroke-width="1.25"/>'
        f'<polygon points="{mx},{my-6.5} {mx-2.5},{my-11} {mx+2.5},{my-11}" fill="{c["dark"]}"/>'
        f'<path d="M 27 73 H {mx-7} V {my}" fill="none" stroke="{c["accent"]}" stroke-width="1.25"/>'
        f'<polygon points="{mx-6.5},{my} {mx-11},{my-2.5} {mx-11},{my+2.5}" fill="{c["accent"]}"/>'
        f'<circle cx="{mx}" cy="{my}" r="6.2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.2"/>'
        f'<line x1="{mx-3.2}" y1="{my-3.2}" x2="{mx+3.2}" y2="{my+3.2}" stroke="{c["dark"]}" stroke-width="1.3"/>'
        f'<line x1="{mx+3.2}" y1="{my-3.2}" x2="{mx-3.2}" y2="{my+3.2}" stroke="{c["dark"]}" stroke-width="1.3"/>'
    )
    # Output Multi-Head Concat 3D slab
    parts.append(
        f'<line x1="{mx+6.2}" y1="{my}" x2="108" y2="{my}" stroke="{c["dark"]}" stroke-width="1.25"/>'
        f'<polygon points="109,58 104.5,55.5 104.5,60.5" fill="{c["dark"]}"/>'
    )
    parts.append(_iso_slab(110, 41, 14, 34, 7, 5, c["light"], c["pale"], c["mid"], c["dark"], sw=1.0))
    parts.append(f'<text x="117" y="61" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Out</text>')
    return (133.0, 86.0, "".join(parts))


def mod_3d_tensor_cube(
    theme: str = "terracotta",
    grid: tuple[int, int] = (4, 4),
    highlights: Sequence[tuple[int, int]] = ((0, 1), (1, 3), (2, 0), (3, 2)),
    crop_box: tuple[float, float, float, float] | None = None,
    depth_slices: int = 3,
) -> tuple[float, float, str]:
    """Canonical TPAMI 3D Gridded Weight/Feature Cube (with depth slice lines, salient cells, optional SVD Top-r crop)."""
    c = _t(theme)
    x, y, w, h, dx, dy = 4.0, 14.0, 48.0, 48.0, 14.0, 10.0
    parts: list[str] = [_iso_slab(x, y, w, h, dx, dy, c["light"], c["pale"], c["mid"], c["dark"], sw=1.1)]
    # Depth slice lines on top & right bevel faces (signature TPAMI 3D tensor look!)
    for s in range(1, depth_slices):
        f = s / depth_slices
        parts.append(
            f'<line x1="{x+dx*f:.1f}" y1="{y-dy*f:.1f}" x2="{x+w+dx*f:.1f}" y2="{y-dy*f:.1f}" stroke="{c["dark"]}" stroke-width="0.65" stroke-opacity="0.65"/>'
            f'<line x1="{x+w+dx*f:.1f}" y1="{y-dy*f:.1f}" x2="{x+w+dx*f:.1f}" y2="{y+h-dy*f:.1f}" stroke="{c["dark"]}" stroke-width="0.65" stroke-opacity="0.65"/>'
        )
    rows, cols = grid
    cw, ch = w / cols, h / rows
    for (r, ci) in highlights:
        if 0 <= r < rows and 0 <= ci < cols:
            parts.append(f'<rect x="{x+ci*cw:.1f}" y="{y+r*ch:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="{c["dark"]}" fill-opacity="0.82"/>')
    for r in range(1, rows):
        parts.append(f'<line x1="{x:.1f}" y1="{y+r*ch:.1f}" x2="{x+w:.1f}" y2="{y+r*ch:.1f}" stroke="{c["dark"]}" stroke-width="0.7" stroke-opacity="0.75"/>')
    for ci in range(1, cols):
        parts.append(f'<line x1="{x+ci*cw:.1f}" y1="{y:.1f}" x2="{x+ci*cw:.1f}" y2="{y+h:.1f}" stroke="{c["dark"]}" stroke-width="0.7" stroke-opacity="0.75"/>')
    if crop_box is not None:
        rx, ry, rw, rh = crop_box
        parts.append(
            f'<rect x="{x+rx*w:.1f}" y="{y+ry*h:.1f}" width="{rw*w:.1f}" height="{rh*h:.1f}" '
            f'fill="none" stroke="{c["accent"]}" stroke-width="1.8" stroke-dasharray="3.2,2.0"/>'
        )
    return (68.0, 66.0, "".join(parts))


def mod_channel_salience_bars(theme: str = "steel", levels: Sequence[int] = (2, 1, 0, 2, 1, 0, 1)) -> tuple[float, float, str]:
    """Canonical Channel-Wise Salience / Pruning / Mixed-Precision Quantization Bar Stack (level 0=pale, 1=mid, 2=dark)."""
    c = _t(theme)
    fills = [c["pale"], c["light"], c["mid"]]
    n = len(levels)
    bw = 11.5
    gap = 1.6
    w_tot = n * bw + (n - 1) * gap + 4.0
    h_tot = 52.0
    parts: list[str] = []
    for i, lv in enumerate(levels):
        bx = 2.0 + i * (bw + gap)
        parts.append(
            f'<rect x="{bx:.1f}" y="2.0" width="{bw:.1f}" height="{h_tot-4.0:.1f}" rx="1.2" '
            f'fill="{fills[min(2, max(0, lv))]}" stroke="{c["dark"]}" stroke-width="1.0"/>'
        )
    return (w_tot, h_tot, "".join(parts))


def mod_fifo_temporal_queue(theme: str = "amber", n_steps: int = 4) -> tuple[float, float, str]:
    """Canonical Online Time-Aware Pixel / KV-Cache FIFO Queue (3D gridded temporal feature cubes inside refreshing frame)."""
    c = _t(theme)
    w_tot, h_tot = 128.0, 48.0
    parts: list[str] = [
        f'<rect x="2" y="2" width="{w_tot-4}" height="{h_tot-4}" rx="4.5" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.2"/>'
    ]
    labels = ["T=N", "T=N−1", "T=2", "T=1"] if n_steps == 4 else [f"t−{n_steps-1-i}" for i in range(n_steps)]
    for i in range(n_steps):
        fx = 8.0 + i * 29.5
        fy = 11.0
        op = 0.35 + 0.18 * i
        parts.append(_iso_slab(fx, fy, 19.0, 19.0, 5.5, 4.0, c["light"], c["pale"], c["mid"], c["dark"], sw=0.9))
        # Tiny 3x3 pixel grid on front face
        for g in (1, 2):
            parts.append(
                f'<line x1="{fx+g*6.33:.1f}" y1="{fy:.1f}" x2="{fx+g*6.33:.1f}" y2="{fy+19:.1f}" stroke="{c["dark"]}" stroke-width="0.5" stroke-opacity="0.5"/>'
                f'<line x1="{fx:.1f}" y1="{fy+g*6.33:.1f}" x2="{fx+19:.1f}" y2="{fy+g*6.33:.1f}" stroke="{c["dark"]}" stroke-width="0.5" stroke-opacity="0.5"/>'
            )
        # Highlighted active pixel cells
        parts.append(f'<rect x="{fx+6.33:.1f}" y="{fy+6.33:.1f}" width="6.33" height="6.33" fill="{c["dark"]}" fill-opacity="{op:.2f}"/>')
        parts.append(f'<text x="{fx+9.5:.1f}" y="40.5" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{labels[i]}</text>')
    return (w_tot, h_tot, "".join(parts))


def mod_svd_lora_hourglass(theme: str = "terracotta") -> tuple[float, float, str]:
    """Canonical SVD Top-r LoRA Hourglass Module (Upper narrow-bottom trapezoid U_r S^{1/2} -> bottleneck r -> Lower narrow-top S^{1/2} V_r)."""
    c = _t(theme)
    parts: list[str] = [
        # Top funnel trapezoid (d -> r)
        f'<polygon points="8,4 58,4 44,28 22,28" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.2" stroke-linejoin="round"/>',
        f'<text x="33" y="19.5" font-family="Helvetica, Arial, sans-serif" font-size="7.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">U<tspan dy="1.8" font-size="5.2">[:r]</tspan><tspan dy="-1.8">S</tspan><tspan dy="-2.2" font-size="5.0">½</tspan></text>',
        # Bottleneck rank r waist connector
        f'<line x1="33" y1="28" x2="33" y2="38" stroke="{c["dark"]}" stroke-width="1.3"/>',
        f'<text x="41" y="35.5" font-family="Helvetica, Arial, sans-serif" font-size="7.5" font-weight="700" fill="{c["accent"]}" font-style="italic">r</text>',
        # Bottom expanding trapezoid (r -> k)
        f'<polygon points="22,38 44,38 58,62 8,62" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.2" stroke-linejoin="round"/>',
        f'<text x="33" y="54.0" font-family="Helvetica, Arial, sans-serif" font-size="7.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">S<tspan dy="-2.2" font-size="5.0">½</tspan><tspan dy="2.2">V</tspan><tspan dy="1.8" font-size="5.2">[:r]</tspan></text>',
    ]
    return (66.0, 66.0, "".join(parts))


def mod_unet_encoder_decoder(theme: str = "plum") -> tuple[float, float, str]:
    """Canonical Diffusion / Vision UNet 3D Slab Hourglass with horizontal skip bridges."""
    c = _t(theme)
    parts: list[str] = []
    # Left encoder slabs (tall -> medium -> short bottleneck) + right decoder slabs (medium -> tall)
    slabs = [
        (4, 12, 10, 56, 6, 4, c["light"]),
        (28, 22, 11, 38, 8, 5, c["mid"]),
        (54, 31, 14, 22, 10, 5, c["dark"]),
        (84, 22, 11, 38, 8, 5, c["mid"]),
        (108, 12, 10, 56, 6, 4, c["light"]),
    ]
    for sx, sy, sw, sh, dx, dy, fill in slabs:
        parts.append(_iso_slab(sx, sy, sw, sh, dx, dy, fill, c["pale"], c["dark"], c["dark"], sw=1.0))
    # Horizontal dashed skip bridges across encoder -> decoder!
    parts.append(
        f'<line x1="20" y1="18" x2="106" y2="18" stroke="{c["accent"]}" stroke-width="1.3" stroke-dasharray="3.0,2.0"/>'
        f'<polygon points="107,18 102,15.5 102,20.5" fill="{c["accent"]}"/>'
        f'<line x1="47" y1="27" x2="82" y2="27" stroke="{c["accent"]}" stroke-width="1.3" stroke-dasharray="3.0,2.0"/>'
        f'<polygon points="83,27 78,24.5 78,29.5" fill="{c["accent"]}"/>'
        f'<text x="64" y="13" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["accent"]}" text-anchor="middle">Skip Bridges</text>'
    )
    # Bottom U-flow arrows
    for x1, x2 in [(21, 27), (47, 53), (78, 83), (103, 107)]:
        parts.append(f'<line x1="{x1}" y1="44" x2="{x2}" y2="44" stroke="{c["dark"]}" stroke-width="1.2"/>')
    return (128.0, 74.0, "".join(parts))


def mod_sram_pim_macro(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical ISSCC/JSSC SRAM-PIM / CIM Macro: WL Driver + 2D Bitcell Crossbar + Local ADC / FPU Readout."""
    c = _t(theme)
    parts: list[str] = [
        # Outer macro die frame
        f'<rect x="2" y="2" width="96" height="72" rx="2.5" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.2"/>',
        # Left Wordline Driver bar
        f'<rect x="6" y="8" width="13" height="44" rx="1.5" fill="{c["mid"]}" stroke="{c["dark"]}" stroke-width="1.0"/>',
        f'<text x="12.5" y="33" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="#FFFFFF" text-anchor="middle" transform="rotate(-90 12.5 30)">WL Drv</text>',
        # Center 4x5 Bitcell Subarray
        f'<rect x="23" y="8" width="52" height="44" rx="1.2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>',
    ]
    for r in range(4):
        for ci in range(5):
            bx, by = 25.5 + ci * 9.6, 10.5 + r * 10.0
            hl = (r + ci) % 3 == 0
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="7.8" height="8.0" rx="0.8" fill="{c["light"] if hl else c["pale"]}" stroke="{c["dark"]}" stroke-width="0.7"/>')
    # Right Local FPU / Shift-Add column
    parts.append(
        f'<rect x="79" y="8" width="15" height="44" rx="1.5" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.0"/>'
        f'<text x="86.5" y="33" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle" transform="rotate(-90 86.5 30)">FPU</text>'
    )
    # Bottom Sense-Amp / ADC Readout Strip
    parts.append(
        f'<rect x="23" y="56" width="52" height="13" rx="1.5" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.0"/>'
        f'<text x="49" y="65.0" font-family="Helvetica, Arial, sans-serif" font-size="6.5" font-weight="700" fill="{c["dark"]}" text-anchor="middle">ADC / Shift-Add</text>'
    )
    return (100.0, 76.0, "".join(parts))


def mod_fp_bfp_mac_pe(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Mixed-Precision Chip MAC PE: Operand Bit-Fields -> 2x4 INT MAC Grid + Shared-Exp Add -> Out."""
    c = _t(theme)
    parts: list[str] = [
        f'<rect x="2" y="2" width="104" height="66" rx="2.5" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.2"/>',
        # Top Shared INT MAC PE Grid
        f'<rect x="7" y="7" width="66" height="36" rx="1.8" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.0"/>',
    ]
    for r in range(2):
        for ci in range(4):
            px, py = 10.5 + ci * 15.2, 11.5 + r * 14.5
            parts.append(
                f'<rect x="{px:.1f}" y="{py:.1f}" width="12.6" height="11.5" rx="1.2" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.9"/>'
                f'<text x="{px+6.3:.1f}" y="{py+8.0:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">MAC</text>'
            )
    # Bottom Shared-Exp Adder bar
    parts.append(
        f'<rect x="7" y="47" width="66" height="15" rx="1.8" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.0"/>'
        f'<text x="40" y="56.8" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["accent"]}" text-anchor="middle">Exp Add (E<tspan dy="1.3" font-size="4.2">a</tspan><tspan dy="-1.3">+E</tspan><tspan dy="1.3" font-size="4.2">b</tspan><tspan dy="-1.3">)</tspan></text>'
    )
    # Right Group Shift & Norm stage
    parts.append(
        f'<rect x="79" y="13" width="22" height="44" rx="1.8" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.0"/>'
        f'<text x="90" y="33" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Norm</text>'
        f'<text x="90" y="43" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">&amp; Out</text>'
        f'<line x1="73" y1="25" x2="79" y2="25" stroke="{c["dark"]}" stroke-width="1.2"/>'
        f'<line x1="73" y1="54" x2="79" y2="54" stroke="{c["accent"]}" stroke-width="1.2"/>'
    )
    return (108.0, 70.0, "".join(parts))


# ---- Epoch F Harvested Canonical Modules ("他山之石" Expansion: 10 -> 13) ----
def mod_routing_switch(theme: str = "terracotta", top_lbl: str = "Modal", bot_lbl: str = "Mask") -> tuple[float, float, str]:
    """Canonical SPDT Electrical Toggle Switch for Modality Dropout, MoE Expert Routing, or Chip MUX Datapaths."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="76" height="54" rx="5.0" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.3"/>',
        # Left top & bottom input terminals
        f'<line x1="2" y1="18" x2="22" y2="18" stroke="{c["dark"]}" stroke-width="1.5"/>',
        f'<line x1="2" y1="40" x2="22" y2="40" stroke="{c["mid"]}" stroke-width="1.5"/>',
        f'<circle cx="24" cy="18" r="3.4" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.4"/>',
        f'<circle cx="24" cy="40" r="3.4" fill="#FFFFFF" stroke="{c["mid"]}" stroke-width="1.4"/>',
        # Right common output terminal + angled toggle lever arm
        f'<circle cx="56" cy="29" r="3.4" fill="{c["accent"]}" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<line x1="59.4" y1="29" x2="78" y2="29" stroke="{c["dark"]}" stroke-width="1.6"/>',
        f'<line x1="53.2" y1="27.4" x2="27.5" y2="19.2" stroke="{c["dark"]}" stroke-width="2.0" stroke-linecap="round"/>',
        # Dashed toggle arc arrow indicating dynamic switching
        f'<path d="M 35 24 A 15 15 0 0 0 35 35" fill="none" stroke="{c["accent"]}" stroke-width="1.1" stroke-dasharray="2.0,1.4"/>',
        f'<text x="12" y="13" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{top_lbl}</text>',
        f'<text x="12" y="51" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["mid"]}" text-anchor="middle">{bot_lbl}</text>',
    ]
    return (80.0, 58.0, "".join(parts))


def mod_cross_attn_block(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Expanded Transformer Cross-Attention Layer (LN -> Self-MHA -> Add&LN -> Cross-MHA -> Add&LN -> FFN)."""
    c = _t(theme)
    parts: list[str] = [
        f'<rect x="2" y="2" width="136" height="58" rx="4.0" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>'
    ]
    # Horizontal chain of vertical architectural pills (classic CVPR/ICLR MGPC/ViT idiom!)
    pills = [
        (10, 12, "LN", "#FFFFFF", c["dark"]),
        (28, 16, "Self\nMHA", c["light"], c["dark"]),
        (50, 13, "Add\n&LN", "#FFFFFF", c["dark"]),
        (69, 16, "Cross\nMHA", c["accent_light"], c["accent"]),
        (91, 13, "Add\n&LN", "#FFFFFF", c["dark"]),
        (110, 18, "FFN", c["mid"], "#FFFFFF"),
    ]
    # Connecting horizontal spine at y=31
    parts.append(f'<line x1="2" y1="31" x2="138" y2="31" stroke="{c["dark"]}" stroke-width="1.2"/>')
    # Residual skip arcs over Self-MHA and Cross-MHA
    parts.append(
        f'<path d="M 7 31 V 10 H 56.5 V 17" fill="none" stroke="{c["dark"]}" stroke-width="1.0"/>'
        f'<path d="M 65.5 31 V 10 H 97.5 V 17" fill="none" stroke="{c["accent"]}" stroke-width="1.0"/>'
        # External K, V injection arrow from bottom into Cross-MHA
        f'<line x1="77" y1="60" x2="77" y2="46" stroke="{c["accent"]}" stroke-width="1.4"/>'
        f'<polygon points="77,45 74.5,49.5 79.5,49.5" fill="{c["accent"]}"/>'
        f'<text x="89" y="56.5" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["accent"]}" text-anchor="middle">K, V</text>'
    )
    for px, pw, plbl, pfill, ptc in pills:
        parts.append(f'<rect x="{px}" y="17" width="{pw}" height="28" rx="2.5" fill="{pfill}" stroke="{c["dark"]}" stroke-width="1.0"/>')
        lns = plbl.split("\n")
        if len(lns) == 1:
            parts.append(f'<text x="{px+pw*0.5:.1f}" y="33.5" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{ptc}" text-anchor="middle">{lns[0]}</text>')
        else:
            parts.append(
                f'<text x="{px+pw*0.5:.1f}" y="28.5" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{ptc}" text-anchor="middle">{lns[0]}</text>'
                f'<text x="{px+pw*0.5:.1f}" y="37.5" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{ptc}" text-anchor="middle">{lns[1]}</text>'
            )
    return (140.0, 62.0, "".join(parts))


def mod_lock_badge(locked: bool = True, theme: str = "slate") -> tuple[float, float, str]:
    """Canonical Frozen (Closed Padlock) vs. Trainable (Open Padlock) foundation-model status badge."""
    c = _t(theme)
    stroke = c["dark"] if locked else c["accent"]
    body_fill = c["light"] if locked else c["accent_light"]
    shackle = (
        f'<path d="M 10 18 V 11 A 8 8 0 0 1 26 11 V 18" fill="none" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round"/>'
        if locked
        else f'<path d="M 10 18 V 10 A 8 8 0 0 1 26 10 V 13" fill="none" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round"/>'
    )
    parts = [
        shackle,
        f'<rect x="6" y="18" width="24" height="20" rx="3.2" fill="{body_fill}" stroke="{stroke}" stroke-width="1.8"/>',
        f'<circle cx="18" cy="26.5" r="2.6" fill="{stroke}"/>',
        f'<line x1="18" y1="28.5" x2="18" y2="33.0" stroke="{stroke}" stroke-width="2.0" stroke-linecap="round"/>',
    ]
    return (36.0, 42.0, "".join(parts))


# ---- Epoch G Harvested Chip, EDA & Photonic Accelerator Modules ("他山之石" Expansion: 13 -> 16) ----
def mod_gate_netlist(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical VLSI Gate-Level Netlist (NAND + Inverter + D-Flip-Flop with clock-edge triangle)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="96" height="58" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<line x1="6" y1="16" x2="18" y2="16" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<line x1="6" y1="26" x2="18" y2="26" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<line x1="6" y1="43" x2="22" y2="43" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<path d="M 18 11 H 30 A 10 10 0 0 1 30 31 H 18 Z" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<circle cx="42" cy="21" r="2.2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<polygon points="22,35 38,43 22,51" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.2"/>',
        f'<circle cx="40.5" cy="43" r="2.2" fill="#FFFFFF" stroke="{c["accent"]}" stroke-width="1.1"/>',
        f'<path d="M 44.2 21 H 54 V 27 H 62" fill="none" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<path d="M 42.7 43 H 54 V 38 H 62" fill="none" stroke="{c["accent"]}" stroke-width="1.2"/>',
        f'<rect x="62" y="15" width="24" height="32" rx="2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<polyline points="62,37 67,40 62,43" fill="none" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<text x="74" y="33" font-family="Helvetica, Arial, sans-serif" font-size="8.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">DFF</text>',
        f'<line x1="86" y1="31" x2="95" y2="31" stroke="{c["dark"]}" stroke-width="1.3"/>',
    ]
    return (100.0, 62.0, "".join(parts))


def mod_afe_adc_chain(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Mixed-Signal Instrumentation Analog Front-End (EMI/MUX -> Differential PGA -> 24-bit ΔΣ ADC)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="116" height="58" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.2"/>',
        f'<rect x="7" y="9" width="18" height="44" rx="2" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.0"/>',
        f'<text x="16" y="33" font-family="Helvetica, Arial, sans-serif" font-size="6.6" font-weight="700" fill="{c["dark"]}" text-anchor="middle" transform="rotate(-90 16 31)">EMI/MUX</text>',
        f'<polygon points="34,13 34,49 62,31" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.3" stroke-linejoin="round"/>',
        f'<text x="44" y="33.5" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">PGA</text>',
        f'<polygon points="70,31 78,15 112,15 112,47 78,47" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.3" stroke-linejoin="round"/>',
        f'<text x="94" y="28" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle">24-bit</text>',
        f'<text x="94" y="39" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle">ΔΣ ADC</text>',
        f'<line x1="25" y1="31" x2="34" y2="31" stroke="{c["dark"]}" stroke-width="1.4"/>',
        f'<line x1="62" y1="31" x2="70" y2="31" stroke="{c["accent"]}" stroke-width="1.4"/>',
    ]
    return (120.0, 62.0, "".join(parts))


def mod_photonic_vca_chain(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Nature Optical Computing Hardware Chain: Mach-Zehnder EOM -> Coiled Dispersive SMF -> Photodiode (PD)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="126" height="52" rx="3.5" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>',
        # Optical fiber backbone y = 24
        f'<line x1="6" y1="24" x2="18" y2="24" stroke="{c["dark"]}" stroke-width="1.5"/>',
        # 1. Mach-Zehnder Electro-Optic Modulator (diamond interferometer!)
        f'<polygon points="18,24 30,12 42,24 30,36" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.4" stroke-linejoin="round"/>',
        f'<line x1="24" y1="18" x2="36" y2="18" stroke="{c["accent"]}" stroke-width="1.3"/>',
        f'<line x1="24" y1="30" x2="36" y2="30" stroke="{c["accent"]}" stroke-width="1.3"/>',
        f'<text x="30" y="48" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">MZM</text>',
        # Connecting fiber
        f'<line x1="42" y1="24" x2="56" y2="24" stroke="{c["dark"]}" stroke-width="1.5"/>',
        # 2. Coiled Single-Mode Dispersive Fiber (3 overlapping loops!)
        f'<circle cx="62" cy="24" r="8.5" fill="none" stroke="{c["mid"]}" stroke-width="1.5"/>',
        f'<circle cx="69" cy="24" r="8.5" fill="none" stroke="{c["mid"]}" stroke-width="1.5"/>',
        f'<circle cx="76" cy="24" r="8.5" fill="none" stroke="{c["mid"]}" stroke-width="1.5"/>',
        f'<text x="69" y="48" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">SMF Coil</text>',
        # Connecting fiber
        f'<line x1="84.5" y1="24" x2="98" y2="24" stroke="{c["dark"]}" stroke-width="1.5"/>',
        # 3. Photodiode (PD) schematic symbol
        f'<rect x="98" y="13" width="22" height="22" rx="2.5" fill="#FFFFFF" stroke="{c["accent"]}" stroke-width="1.3"/>',
        f'<polygon points="103,18 103,30 113,24" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.2"/>',
        f'<line x1="113" y1="18" x2="113" y2="30" stroke="{c["accent"]}" stroke-width="1.4"/>',
        f'<text x="109" y="48" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle">PD (Σ)</text>',
    ]
    return (130.0, 56.0, "".join(parts))


# ---- Epoch H Harvested Canonical Modules ("他山之石" Expansion: 16 -> 19) ----
def mod_hybrid_bond_cross_section(theme: str = "terracotta") -> tuple[float, float, str]:
    """Canonical 3D Cu-Cu Hybrid Bonding Cross-Section with Misalignment s, Lightning Breakdown CD↓, and Zigzag Contact Resistor R↑."""
    c = _t(theme)
    parts = [
        # Top & Bottom Si wafer substrates
        '<rect x="4" y="4" width="132" height="14" fill="#CBD5E1" stroke="#334155" stroke-width="1.1"/>',
        '<text x="70" y="13.5" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="#0F172A" text-anchor="middle">Si Wafer</text>',
        '<rect x="4" y="18" width="132" height="22" fill="#EFF5FA" stroke="#475569" stroke-width="0.9"/>',
        '<rect x="4" y="40" width="132" height="22" fill="#E6F2F1" stroke="#475569" stroke-width="0.9"/>',
        '<line x1="2" y1="40" x2="138" y2="40" stroke="#1E293B" stroke-width="1.0" stroke-dasharray="3,2"/>',
        '<rect x="4" y="62" width="132" height="14" fill="#CBD5E1" stroke="#334155" stroke-width="1.1"/>',
        '<text x="70" y="71.5" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="#0F172A" text-anchor="middle">Si Wafer</text>',
        # Misaligned Cu pads
        '<rect x="16" y="40" width="34" height="22" fill="#D98A54" stroke="#8F3118" stroke-width="1.2"/>',
        '<rect x="82" y="40" width="34" height="22" fill="#D98A54" stroke="#8F3118" stroke-width="1.2"/>',
        '<rect x="34" y="18" width="28" height="22" fill="#E6A972" stroke="#8F3118" stroke-width="1.2"/>',
        '<rect x="98" y="18" width="28" height="22" fill="#E6A972" stroke="#8F3118" stroke-width="1.2"/>',
        # Lightning bolt breakdown glyph in narrowed CD gap (x=62..82)
        '<polygon points="73,22 68,31 73,31 69,39 78,29 73,29" fill="#EAB308" stroke="#8F3118" stroke-width="0.8" stroke-linejoin="round"/>',
        '<text x="72" y="54" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="#8F3118" text-anchor="middle">CD↓</text>',
        # Zigzag contact resistor glyph across narrowed Cu-Cu overlap (x=98..116)
        '<polyline points="107,26 107,32 103,34 111,37 103,40 111,43 103,46 107,48 107,54" fill="none" stroke="#0F172A" stroke-width="1.3" stroke-linejoin="round"/>',
        f'<text x="120" y="32" font-family="Helvetica, Arial, sans-serif" font-size="7.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle">R↑</text>',
        # Misalignment shift s
        '<line x1="34" y1="45" x2="50" y2="45" stroke="#1E4668" stroke-width="1.5"/>',
        '<text x="42" y="55" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="#1E4668" text-anchor="middle" font-style="italic">s</text>',
    ]
    return (140.0, 80.0, "".join(parts))


def mod_mrr_weight_bank(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical CMOS Silicon Photonic WDM Micro-Ring Resonator (MRR) Weight Bank with Heater Ticks + Balanced PD."""
    c = _t(theme)
    ring_cols = ["#1E4668", "#2A7F7D", "#B87A1E", "#C24E2D"]
    parts = [
        f'<rect x="2" y="2" width="126" height="62" rx="3.0" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<line x1="6" y1="15" x2="98" y2="15" stroke="{c["dark"]}" stroke-width="2.0"/>',
        f'<line x1="6" y1="47" x2="98" y2="47" stroke="{c["mid"]}" stroke-width="2.0"/>',
    ]
    for i, rc in enumerate(ring_cols):
        cx = 22 + i * 21
        parts.append(
            f'<circle cx="{cx}" cy="31" r="9.8" fill="{rc}" fill-opacity="0.14" stroke="{rc}" stroke-width="1.7"/>'
            # Thermal heater tuning diagonal arrow across ring (Nature Electronics idiom!)
            f'<line x1="{cx-7}" y1="38" x2="{cx+7}" y2="24" stroke="{rc}" stroke-width="1.1" stroke-dasharray="1.8,1.2"/>'
            f'<text x="{cx}" y="33.8" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{rc}" text-anchor="middle">w<tspan dy="1.2" font-size="4.8">{i+1}</tspan></text>'
        )
    parts.append(
        f'<polygon points="101,13 101,49 122,31" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.3" stroke-linejoin="round"/>'
        f'<text x="108" y="26" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">+</text>'
        f'<text x="108" y="40" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["mid"]}" text-anchor="middle">−</text>'
        f'<text x="64" y="59" font-family="Helvetica, Arial, sans-serif" font-size="6.3" font-weight="700" fill="#334155" text-anchor="middle">WDM MRR + Heater + BPD</text>'
    )
    return (130.0, 66.0, "".join(parts))


def mod_evolution_curve_card(theme: str = "steel", metric: str = "Obj ↓") -> tuple[float, float, str]:
    """Canonical Embedded Evolutionary Optimization Trajectory Card (monotonic descent + milestone nodes, EvoPlace/FunSearch idiom)."""
    c = _t(theme)
    pts = [(16, 14), (34, 28), (54, 37), (76, 43), (96, 46)]
    poly = " ".join(f"{x},{y}" for x, y in pts)
    parts = [
        f'<rect x="2" y="2" width="108" height="62" rx="3.0" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>',
        '<line x1="12" y1="8" x2="12" y2="54" stroke="#334155" stroke-width="1.2"/>',
        '<line x1="12" y1="54" x2="104" y2="54" stroke="#334155" stroke-width="1.2"/>',
        f'<polyline points="{poly}" fill="none" stroke="{c["accent"]}" stroke-width="2.0" stroke-linejoin="round"/>',
    ]
    for i, (x, y) in enumerate(pts):
        fc = "#FFFFFF" if i < len(pts) - 1 else c["accent"]
        parts.append(f'<circle cx="{x}" cy="{y}" r="3.0" fill="{fc}" stroke="{c["accent"]}" stroke-width="1.3"/>')
    parts.append(
        f'<text x="62" y="18" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{metric}</text>'
        f'<text x="58" y="61" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="#475569" text-anchor="middle">Generations →</text>'
    )
    return (112.0, 66.0, "".join(parts))


# ---- Epoch I Harvested Canonical Modules ("他山之石" Expansion: 19 -> 22) ----
def mod_activation_spike_surface(theme: str = "terracotta", mode: str = "outlier") -> tuple[float, float, str]:
    """Canonical Isometric 3D Token x Channel LLM Activation Spike Surface (mode='outlier'|'rotated'|'flat', PrefixQuant idiom)."""
    c = _t(theme)
    parts = [
        '<rect x="2" y="2" width="124" height="80" rx="3" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.0"/>',
        '<polygon points="16,56 64,72 114,54 66,38" fill="#F1F5F9" stroke="#64748B" stroke-width="1.0"/>',
        '<line x1="16" y1="56" x2="16" y2="12" stroke="#334155" stroke-width="1.1"/>',
    ]
    for ti in range(5):
        for ci in range(6):
            u, v = (ti + 0.5) / 5.0, (ci + 0.5) / 6.0
            bx, by = 16 + u * 48 + v * 50, 56 + u * 16 - v * 18
            if mode == "outlier":
                hi = (ti == 0 and ci in (1, 4)) or (ti == 1 and ci == 4)
                h = 30.0 if (ti == 0 and ci == 4) else (22.0 if hi else 2.2)
                col, strk = (c["accent"], c["dark"]) if hi else ("#94A3B8", "#64748B")
            elif mode == "rotated":
                h = 17.0 + (ci % 2) * 3.0 if ti == 0 else 3.0
                col, strk = (c["mid"], c["dark"]) if ti == 0 else ("#94A3B8", "#64748B")
            else:
                h = 3.2 + (ci % 3) * 0.7
                col, strk = c["mid"], c["dark"]
            parts.append(
                f'<rect x="{bx-2.4:.1f}" y="{by-h:.1f}" width="4.8" height="{h:.1f}" '
                f'fill="{col}" fill-opacity="0.86" stroke="{strk}" stroke-width="0.65"/>'
            )
    parts.append('<text x="34" y="77" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#475569" text-anchor="middle">Tokens</text>')
    parts.append('<text x="96" y="74" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#475569" text-anchor="middle">Channels</text>')
    return (128.0, 84.0, "".join(parts))


def mod_pqc_quantum_circuit(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Parameterized Quantum Circuit U(Θ, t) with Time Embedding R(t), CNOT Gate, and Non-Unitary Partial Trace Tr_anc."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="136" height="66" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        '<line x1="14" y1="15" x2="128" y2="15" stroke="#1E293B" stroke-width="1.1"/>',
        '<line x1="14" y1="28" x2="128" y2="28" stroke="#1E293B" stroke-width="1.1"/>',
        '<line x1="14" y1="41" x2="128" y2="41" stroke="#1E293B" stroke-width="1.1"/>',
        f'<line x1="14" y1="56" x2="106" y2="56" stroke="{c["accent"]}" stroke-width="1.1" stroke-dasharray="2.5,1.5"/>',
        f'<rect x="20" y="9" width="22" height="38" rx="2" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<text x="31" y="30" font-family="Helvetica, Arial, sans-serif" font-size="6.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">R(t)</text>',
        f'<rect x="50" y="8" width="44" height="54" rx="2.5" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.3"/>',
        f'<text x="72" y="31" font-family="Helvetica, Arial, sans-serif" font-size="7.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">U(Θ, t)</text>',
        f'<text x="72" y="42" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="600" fill="{c["dark"]}" text-anchor="middle">Shared PQC</text>',
        f'<circle cx="101" cy="15" r="2.2" fill="{c["dark"]}"/>',
        f'<line x1="101" y1="15" x2="101" y2="28" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<circle cx="101" cy="28" r="3.4" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>',
        f'<line x1="98.5" y1="28" x2="103.5" y2="28" stroke="{c["dark"]}" stroke-width="0.9"/>',
        f'<line x1="101" y1="25.5" x2="101" y2="30.5" stroke="{c["dark"]}" stroke-width="0.9"/>',
        f'<rect x="106" y="48" width="28" height="15" rx="2" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.1"/>',
        f'<text x="120" y="57.5" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["accent"]}" text-anchor="middle">Tr<tspan dy="1.2" font-size="4.6">anc</tspan></text>',
    ]
    return (140.0, 70.0, "".join(parts))


def mod_gaussian_voxel_grid(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Continuous 3D Gaussian Ellipsoids (μ, s, r) over Voxel/BEV Grid (3DGS / GaussianFusion idiom)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="110" height="62" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>',
        '<line x1="39" y1="6" x2="39" y2="51" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2,1.5"/>',
        '<line x1="75" y1="6" x2="75" y2="51" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2,1.5"/>',
        '<line x1="8" y1="28" x2="106" y2="28" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="2,1.5"/>',
    ]
    ells = [
        (23, 18, 13, 6.5, -15, c["mid"]), (57, 18, 14, 6.5, 12, c["dark"]), (91, 18, 12, 6.5, -10, c["accent"]),
        (23, 39, 12, 6.5, 20, c["accent"]), (57, 39, 14, 7.0, -14, c["mid"]), (91, 39, 12, 6.0, 16, c["dark"]),
    ]
    for cx, cy, rx, ry, ang, col in ells:
        parts.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}" fill-opacity="0.34" '
            f'stroke="{col}" stroke-width="1.3" transform="rotate({ang} {cx} {cy})"/>'
            f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="{col}"/>'
        )
    parts.append(f'<text x="57" y="59.5" font-family="Helvetica, Arial, sans-serif" font-size="6.5" font-weight="700" fill="{c["dark"]}" text-anchor="middle">3D Gaussians (μ, s, r)</text>')
    return (114.0, 66.0, "".join(parts))


# ---- Epoch J Harvested Canonical Modules ("他山之石" Expansion: 22 -> 25) ----
def mod_metasurface_d2nn_stack(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Isometric Multi-Layer Programmable Metasurface / Optical Diffractive Neural Network (Nature Electronics idiom)."""
    c = _t(theme)
    pal = [c["dark"], c["mid"], "#C99235", c["accent"]]
    parts = [f'<rect x="2" y="2" width="156" height="78" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.0"/>']
    for r in (7, 13, 19):
        parts.append(f'<path d="M {12+r*0.35:.1f} {40-r:.1f} A {r} {r} 0 0 1 {12+r*0.35:.1f} {40+r:.1f}" fill="none" stroke="{c["accent"]}" stroke-width="1.2"/>')
    lxs = [36, 74, 112]
    for li, lx in enumerate(lxs):
        if li < 2:
            nx = lxs[li + 1]
            for y0, y1 in [(24, 20), (40, 40), (56, 60), (24, 56), (56, 24)]:
                parts.append(f'<line x1="{lx+15}" y1="{y0}" x2="{nx-2}" y2="{y1}" stroke="#64748B" stroke-width="0.7" stroke-dasharray="2,1.5"/>')
        parts.append(f'<polygon points="{lx},14 {lx+16},21 {lx+16},64 {lx},57" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.2"/>')
        for r in range(4):
            for ci in range(3):
                u, v = (ci + 0.5) / 3.0, (r + 0.5) / 4.0
                parts.append(f'<circle cx="{lx+u*16:.1f}" cy="{14+u*7+v*43:.1f}" r="1.9" fill="{pal[(li+r+ci)%4]}" fill-opacity="0.88"/>')
    parts.append(f'<polygon points="142,22 150,26 150,56 142,52" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.2"/>')
    parts.append(f'<text x="80" y="74" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Programmable Metasurface D²NN</text>')
    return (160.0, 82.0, "".join(parts))


def mod_token_prune_strip(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Token Pruning & Compression Strip: Kept (Solid) vs Pruned (Red-X Dashed) Visual/LLM Tokens (ICLR idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="116" height="58" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>']
    pruned = {(0, 1), (0, 2), (1, 1), (1, 3), (0, 4)}
    for r in range(2):
        for ci in range(5):
            x, y = 10 + ci * 20, 10 + r * 17
            if (r, ci) in pruned:
                parts.append(f'<rect x="{x}" y="{y}" width="16" height="12" rx="1.5" fill="#FFFFFF" stroke="{c["accent"]}" stroke-width="0.9" stroke-dasharray="2,1"/>')
                parts.append(f'<line x1="{x+3}" y1="{y+2.5}" x2="{x+13}" y2="{y+9.5}" stroke="{c["accent"]}" stroke-width="1.2"/>')
                parts.append(f'<line x1="{x+13}" y1="{y+2.5}" x2="{x+3}" y2="{y+9.5}" stroke="{c["accent"]}" stroke-width="1.2"/>')
            else:
                parts.append(f'<rect x="{x}" y="{y}" width="16" height="12" rx="1.5" fill="{c["mid"]}" fill-opacity="0.85" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.append(f'<text x="60" y="54" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Kept vs Pruned Tokens (−50%)</text>')
    return (120.0, 62.0, "".join(parts))


def mod_silicon_qd_mos_stack(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Planar CMOS Si-MOS/SiGe Double Quantum Dot Cross-Section with Plunger/Barrier Gates & Spin Qubits."""
    c = _t(theme)
    parts = [
        '<rect x="2" y="2" width="136" height="82" rx="3" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.0"/>',
        f'<rect x="6" y="38" width="128" height="22" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.1"/>',
        '<rect x="6" y="30" width="128" height="8" fill="#E6F2F1" stroke="#475569" stroke-width="0.9"/>',
        '<rect x="14" y="16" width="14" height="14" rx="1.2" fill="#94A3B8" stroke="#334155" stroke-width="0.9"/>',
        '<rect x="32" y="10" width="18" height="20" rx="1.2" fill="#D98A54" stroke="#8F3118" stroke-width="1.0"/>',
        '<rect x="54" y="16" width="14" height="14" rx="1.2" fill="#94A3B8" stroke="#334155" stroke-width="0.9"/>',
        '<rect x="72" y="10" width="18" height="20" rx="1.2" fill="#D98A54" stroke="#8F3118" stroke-width="1.0"/>',
        '<rect x="94" y="16" width="14" height="14" rx="1.2" fill="#94A3B8" stroke="#334155" stroke-width="0.9"/>',
        '<rect x="112" y="16" width="16" height="14" rx="1.2" fill="#2A7F7D" stroke="#1C5A58" stroke-width="0.9"/>',
        f'<ellipse cx="41" cy="46" rx="9" ry="5" fill="{c["accent"]}" fill-opacity="0.30" stroke="{c["accent"]}" stroke-width="1.1"/>',
        f'<ellipse cx="81" cy="46" rx="9" ry="5" fill="{c["mid"]}" fill-opacity="0.30" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<line x1="50" y1="46" x2="72" y2="46" stroke="{c["dark"]}" stroke-width="1.1" stroke-dasharray="2,1.3"/>',
        f'<path d="M 10,66 L 26,66 Q 41,82 55,69 Q 61,66 67,69 Q 81,82 96,66 L 130,66" fill="none" stroke="{c["dark"]}" stroke-width="1.4"/>',
        f'<text x="41" y="23" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#5E200E" text-anchor="middle">P1</text>',
        f'<text x="81" y="23" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#5E200E" text-anchor="middle">P2</text>',
    ]
    return (140.0, 86.0, "".join(parts))


# ---- Epoch K Harvested Canonical Modules ("他山之石" Expansion: 25 -> 28) ----
def mod_multiagent_comm_graph(theme: str = "teal", sparse: bool = True) -> tuple[float, float, str]:
    """Canonical Multi-Agent V2V Collaborative Communication Graph with Sparse/Pruned Links & Packet Badges (PragComm idiom)."""
    c = _t(theme)
    link_col = "#94A3B8" if sparse else c["accent"]
    link_w = "1.0" if sparse else "2.2"
    dash_attr = 'stroke-dasharray="2.5,2"' if sparse else ""
    parts = [
        f'<rect x="2" y="2" width="116" height="66" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>',
        # 3 Agent nodes (top hub + 2 bottom collaborators)
        f'<line x1="60" y1="18" x2="26" y2="48" stroke="{c["dark"]}" stroke-width="1.6"/>',
        f'<line x1="60" y1="18" x2="94" y2="48" stroke="{link_col}" stroke-width="{link_w}" {dash_attr}/>',
        f'<line x1="26" y1="48" x2="94" y2="48" stroke="{c["mid"]}" stroke-width="1.4"/>',
        # Nodes
        f'<circle cx="60" cy="18" r="8.5" fill="{c["dark"]}"/>',
        '<text x="60" y="20.5" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="#FFFFFF" text-anchor="middle">Ego</text>',
        f'<circle cx="26" cy="48" r="8.5" fill="{c["mid"]}"/>',
        '<text x="26" y="50.5" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="#FFFFFF" text-anchor="middle">A1</text>',
        f'<circle cx="94" cy="48" r="8.5" fill="#64748B"/>',
        '<text x="94" y="50.5" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="#FFFFFF" text-anchor="middle">A2</text>',
    ]
    if sparse:
        parts.append(f'<line x1="74" y1="29" x2="82" y2="37" stroke="{c["accent"]}" stroke-width="1.6"/>')
        parts.append(f'<line x1="82" y1="29" x2="74" y2="37" stroke="{c["accent"]}" stroke-width="1.6"/>')
    parts.append(f'<text x="60" y="64" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{"Pragmatic Sparse Links" if sparse else "Dense V2V Graph"}</text>')
    return (120.0, 70.0, "".join(parts))


def mod_camera_pose_traj(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical SLAM Camera Frustum & Adaptive Pose Trajectory Card (Noisy Drift vs Robust Path, RoGER-SLAM idiom)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="112" height="58" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<path d="M 12,44 Q 34,12 58,31 T 104,18" fill="none" stroke="{c["accent"]}" stroke-width="1.3" stroke-dasharray="2.5,1.8"/>',
        f'<path d="M 12,44 Q 36,23 60,29 T 104,22" fill="none" stroke="{c["dark"]}" stroke-width="2.0"/>',
        f'<polygon points="34,27 42,23 42,31" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.9"/>',
        f'<polygon points="75,23 83,19 83,27" fill="{c["pale"]}" stroke="{c["mid"]}" stroke-width="0.9"/>',
        f'<text x="58" y="54" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">6-DoF Pose Trajectory</text>',
    ]
    return (116.0, 62.0, "".join(parts))


def mod_4d_spacetime_cubes(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical 4D Space-Time World Model Sequence: Progressive 3D Volumetric Cubes Along Temporal Axis t."""
    c = _t(theme)
    cols = [c["dark"], c["mid"], c["accent"]]
    parts = [f'<rect x="2" y="2" width="112" height="62" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>']
    for i, col in enumerate(cols):
        ox, oy = 12 + i * 32, 22 - i * 3
        parts.append(f'<rect x="{ox}" y="{oy}" width="20" height="20" fill="{col}" fill-opacity="0.30" stroke="{col}" stroke-width="1.1"/>')
        parts.append(f'<polygon points="{ox},{oy} {ox+7},{oy-6} {ox+27},{oy-6} {ox+20},{oy}" fill="{col}" fill-opacity="0.52" stroke="{col}" stroke-width="1.0"/>')
        parts.append(f'<polygon points="{ox+20},{oy} {ox+27},{oy-6} {ox+27},{oy+14} {ox+20},{oy+20}" fill="{col}" fill-opacity="0.70" stroke="{col}" stroke-width="1.0"/>')
    parts.append(f'<line x1="12" y1="50" x2="102" y2="50" stroke="{c["dark"]}" stroke-width="1.4"/>')
    parts.append(f'<polygon points="105,50 99,47 99,53" fill="{c["dark"]}"/>')
    parts.append(f'<text x="58" y="60" font-family="Helvetica, Arial, sans-serif" font-size="6.3" font-weight="700" fill="{c["dark"]}" text-anchor="middle">4D Space–Time (X, Y, Z, t)</text>')
    return (116.0, 66.0, "".join(parts))


# ---- Epoch L Harvested Canonical Modules ("他山之石" Expansion: 28 -> 31) ----
def mod_band_tunnel_diagram(theme: str = "terracotta") -> tuple[float, float, str]:
    """Canonical Semiconductor MIS Energy Band Diagram (Metal E_F -> Dielectric Tunnel Barrier -> 2D Channel E_C/E_V)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="132" height="80" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>',
        '<rect x="10" y="32" width="26" height="38" fill="#CBD5E1" stroke="#334155" stroke-width="1.0"/>',
        '<text x="23" y="54" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="#0F172A" text-anchor="middle">Metal</text>',
        '<polygon points="36,14 74,22 74,70 36,70" fill="#F5E7CC" fill-opacity="0.72" stroke="#7A4F0E" stroke-width="1.2"/>',
        '<text x="55" y="61" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#7A4F0E" text-anchor="middle">Barrier</text>',
        '<line x1="74" y1="34" x2="124" y2="34" stroke="#1C5A58" stroke-width="1.5"/>',
        '<line x1="74" y1="58" x2="124" y2="58" stroke="#1E4668" stroke-width="1.5"/>',
        '<text x="100" y="30" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#1C5A58" text-anchor="middle">E<tspan dy="1.2" font-size="4.4">C</tspan></text>',
        '<text x="100" y="68" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#1E4668" text-anchor="middle">E<tspan dy="1.2" font-size="4.4">V</tspan></text>',
        f'<path d="M 28,40 Q 42,34 50,40 T 72,40 L 92,40" fill="none" stroke="{c["accent"]}" stroke-width="1.8"/>',
        f'<polygon points="95,40 89,37 89,43" fill="{c["accent"]}"/>',
    ]
    return (136.0, 84.0, "".join(parts))


def mod_organoid_mea_reservoir(theme: str = "terracotta") -> tuple[float, float, str]:
    """Canonical Bio-Neuromorphic Reservoir / Brain Organoid Spheroid on Isometric HD-MEA Chip (Brainoware idiom)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="136" height="76" rx="3" fill="#FFFDF8" stroke="{c["dark"]}" stroke-width="1.1"/>',
        '<polygon points="14,54 42,39 126,48 98,64" fill="#DCE9F4" stroke="#1E4668" stroke-width="1.1"/>',
        f'<ellipse cx="70" cy="34" rx="30" ry="19" fill="{c["light"]}" fill-opacity="0.82" stroke="{c["dark"]}" stroke-width="1.3"/>',
    ]
    nodes = [(54, 32), (65, 24), (80, 26), (86, 36), (72, 41), (59, 41)]
    for i, j in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (1, 4), (0, 2)]:
        parts.append(f'<line x1="{nodes[i][0]}" y1="{nodes[i][1]}" x2="{nodes[j][0]}" y2="{nodes[j][1]}" stroke="#1C5A58" stroke-width="1.0"/>')
    for nx, ny in nodes:
        parts.append(f'<circle cx="{nx}" cy="{ny}" r="2.4" fill="{c["accent"]}" stroke="#FFFFFF" stroke-width="0.6"/>')
    parts.append(f'<text x="70" y="73" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Adaptive Reservoir on MEA</text>')
    return (140.0, 80.0, "".join(parts))


def mod_mzi_photonic_mesh(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Clements Universal Rectangular MZI Photonic Interferometer Mesh with Thermo-Optic Phase Shifters."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="142" height="66" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>']
    ys = [12, 20, 28, 36, 44, 52]
    for y in ys:
        parts.append(f'<line x1="8" y1="{y}" x2="136" y2="{y}" stroke="{c["dark"]}" stroke-width="1.1"/>')
    for ci, x0 in enumerate([20, 44, 68, 92, 116]):
        for r in range(0 if ci % 2 == 0 else 1, 5, 2):
            y1, y2 = ys[r], ys[r + 1]
            parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x0+10}" y2="{y2}" stroke="{c["mid"]}" stroke-width="1.0"/>')
            parts.append(f'<line x1="{x0}" y1="{y2}" x2="{x0+10}" y2="{y1}" stroke="{c["mid"]}" stroke-width="1.0"/>')
            parts.append(f'<rect x="{x0+2}" y="{y1-2.0}" width="6" height="2.8" rx="0.7" fill="{c["accent"]}"/>')
    parts.append(f'<text x="73" y="63" font-family="Helvetica, Arial, sans-serif" font-size="6.1" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Universal MZI Photonic Mesh</text>')
    return (146.0, 70.0, "".join(parts))


# ---- Epoch M Harvested Canonical Modules ("他山之石" Expansion: 31 -> 33) ----
def mod_islands_program_db(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Evolutionary Multi-Island Programs Database with Elite Sampling & Migration Arc (Nature FunSearch idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="128" height="62" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>']
    for cx, cy, col, lbl in [(24, 24, c["dark"], "I1"), (64, 24, c["mid"], "I2"), (104, 24, c["accent"], "I3")]:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="16" ry="11" fill="#FFFFFF" stroke="{col}" stroke-width="1.2"/>')
        parts.append(f'<circle cx="{cx-5}" cy="{cy-2}" r="2.2" fill="{col}"/>')
        parts.append(f'<circle cx="{cx+4}" cy="{cy+2}" r="2.6" fill="{col}"/>')
        parts.append(f'<text x="{cx}" y="44" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{col}" text-anchor="middle">{lbl}</text>')
    parts.append(f'<path d="M 64,13 Q 84,5 104,13" fill="none" stroke="{c["accent"]}" stroke-width="1.1" stroke-dasharray="2,1.3"/>')
    parts.append(f'<text x="66" y="58" font-family="Helvetica, Arial, sans-serif" font-size="6.1" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Islands DB · Best-Shot</text>')
    return (132.0, 66.0, "".join(parts))


def mod_code_prompt_card(theme: str = "amber") -> tuple[float, float, str]:
    """Canonical LLM Code-Prompt & Verified Evaluation Card (v0 + v1 -> LLM completes v2 with ✓/✗ scorer badges)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="116" height="62" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<rect x="8" y="8" width="84" height="14" rx="2" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="0.8"/>',
        f'<text x="50" y="17.2" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">def fn_v0(): ... (s0)</text>',
        '<circle cx="102" cy="15" r="5" fill="#CFEAE7" stroke="#1C5A58" stroke-width="0.9"/>',
        '<text x="102" y="17.2" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="#1C5A58" text-anchor="middle">✓</text>',
        f'<rect x="8" y="25" width="84" height="14" rx="2" fill="{c["light"]}" stroke="{c["mid"]}" stroke-width="0.8"/>',
        f'<text x="50" y="34.2" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">def fn_v1(): ... (s1)</text>',
        '<circle cx="102" cy="32" r="5" fill="#F4D9D0" stroke="#8F3118" stroke-width="0.9"/>',
        '<text x="102" y="34.2" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="#8F3118" text-anchor="middle">✗</text>',
        f'<rect x="8" y="42" width="100" height="16" rx="2" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.9" stroke-dasharray="2.5,1.5"/>',
        f'<text x="58" y="52.2" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["accent"]}" text-anchor="middle">def fn_v2(): [LLM Complete]</text>',
    ]
    return (120.0, 66.0, "".join(parts))


# ---- Epoch N Harvested Canonical Modules ("他山之石" Expansion: 33 -> 36) ----
def mod_hierarchical_temporal_hops(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Multi-Scale Greedy Temporal Forecast Aggregation Chain (FM24 -> FM6 -> FM1, Nature Pangu-Weather idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="176" height="54" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>']
    nodes = [(18, "A₀", c["dark"]), (56, "Â₂₄", c["dark"]), (94, "Â₄₈", c["mid"]), (130, "Â₅₄", "#B87A1E"), (162, "Â₅₆", c["accent"])]
    hops = [(18, 56, "FM24", c["dark"], 10), (56, 94, "FM24", c["dark"], 10), (94, 130, "FM6", c["mid"], 14), (130, 162, "FM1", c["accent"], 18)]
    for x1, x2, lbl, col, ay in hops:
        xm = (x1 + x2) * 0.5
        parts.append(f'<path d="M {x1},36 Q {xm:.1f},{ay} {x2-3},36" fill="none" stroke="{col}" stroke-width="1.4"/>')
        parts.append(f'<text x="{xm:.1f}" y="{ay+6}" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{col}" text-anchor="middle">{lbl}</text>')
    for nx, lbl, col in nodes:
        parts.append(f'<circle cx="{nx}" cy="39" r="7.2" fill="#FFFFFF" stroke="{col}" stroke-width="1.2"/>')
        parts.append(f'<text x="{nx}" y="41.2" font-family="Helvetica, Arial, sans-serif" font-size="5.4" font-weight="700" fill="{col}" text-anchor="middle">{lbl}</text>')
    return (180.0, 58.0, "".join(parts))


def mod_rssm_world_model(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Unrolled Recurrent State-Space World Model (h_t spine + discrete z_t + dec/enc, Nature Dreamer idiom)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="146" height="68" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<line x1="14" y1="30" x2="136" y2="30" stroke="{c["dark"]}" stroke-width="1.5"/>',
    ]
    for idx, cx in enumerate([32, 75, 118]):
        tl = ["t−1", "t", "t+1"][idx]
        parts.append(f'<rect x="{cx-9}" y="22" width="18" height="15" rx="2" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.1"/>')
        parts.append(f'<text x="{cx}" y="31.8" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">h<tspan dy="1.1" font-size="4.2">{tl}</tspan></text>')
        parts.append(f'<circle cx="{cx}" cy="50" r="7.5" fill="{c["pale"]}" stroke="{c["mid"]}" stroke-width="1.1"/>')
        parts.append(f'<text x="{cx}" y="52.2" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["mid"]}" text-anchor="middle">z<tspan dy="1.1" font-size="4.2">{tl}</tspan></text>')
        parts.append(f'<line x1="{cx}" y1="37" x2="{cx}" y2="42.5" stroke="{c["mid"]}" stroke-width="1.1"/>')
        parts.append(f'<rect x="{cx-10}" y="7" width="20" height="10" rx="1.6" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.9"/>')
        parts.append(f'<text x="{cx}" y="14" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="{c["accent"]}" text-anchor="middle">x̂, r</text>')
        parts.append(f'<line x1="{cx}" y1="22" x2="{cx}" y2="17" stroke="{c["accent"]}" stroke-width="1.0"/>')
    return (150.0, 72.0, "".join(parts))


def mod_2d_axial_table_attn(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical 2D Cell-Level Two-Way Axial Attention (1. Row Feature Attn -> 2. Col Sample Attn, Nature TabPFN / AlphaFold idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="156" height="66" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>']
    for r in range(3):
        for ci in range(4):
            x, y = 10 + ci * 14, 16 + r * 12
            fc = c["accent_light"] if r == 1 else c["pale"]
            sc = c["accent"] if r == 1 else "#64748B"
            parts.append(f'<rect x="{x}" y="{y}" width="12" height="9.5" rx="1.2" fill="{fc}" stroke="{sc}" stroke-width="0.9"/>')
    parts.append(f'<line x1="12" y1="32.5" x2="62" y2="32.5" stroke="{c["accent"]}" stroke-width="1.3"/>')
    parts.append(f'<text x="37" y="12" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["accent"]}" text-anchor="middle">1. Row Attn</text>')
    parts.append(f'<line x1="69" y1="33" x2="87" y2="33" stroke="{c["dark"]}" stroke-width="1.5"/>')
    parts.append(f'<polygon points="90,33 84,30 84,36" fill="{c["dark"]}"/>')
    for r in range(3):
        for ci in range(4):
            x, y = 94 + ci * 14, 16 + r * 12
            fc = c["light"] if ci == 2 else c["pale"]
            sc = c["dark"] if ci == 2 else "#64748B"
            parts.append(f'<rect x="{x}" y="{y}" width="12" height="9.5" rx="1.2" fill="{fc}" stroke="{sc}" stroke-width="0.9"/>')
    parts.append(f'<line x1="128" y1="18" x2="128" y2="49" stroke="{c["dark"]}" stroke-width="1.3"/>')
    parts.append(f'<text x="122" y="12" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["dark"]}" text-anchor="middle">2. Col Attn</text>')
    parts.append(f'<text x="80" y="62" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="#334155" text-anchor="middle">2D Axial Cell Attention (Row + Col)</text>')
    return (160.0, 70.0, "".join(parts))


# ---- Epoch O Harvested Canonical Modules ("他山之石" Expansion: 36 -> 39) ----
def mod_exploded_wearable_stack(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Exploded 4-Layer Flexible Wearable / Epidermal E-Skin Isometric Stack (Nature Electronics CARES idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="156" height="80" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>']
    layers = [
        (14, c["light"], c["dark"], "Flexible PCB / BLE"),
        (31, "#CFEAE7", "#1C5A58", "Biosensor Array"),
        (48, "#F5E7CC", "#7A4F0E", "Vital Sign Layer"),
        (65, c["accent_light"], c["accent"], "Microfluidic Skin"),
    ]
    for y0, fc, sc, lbl in layers:
        parts.append(f'<polygon points="10,{y0+5} 42,{y0-4} 84,{y0+2} 52,{y0+11}" fill="{fc}" stroke="{sc}" stroke-width="1.1"/>')
        parts.append(f'<line x1="78" y1="{y0+4}" x2="88" y2="{y0+4}" stroke="{sc}" stroke-width="0.9"/>')
        parts.append(f'<text x="91" y="{y0+6.2}" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{sc}">{lbl}</text>')
    return (160.0, 84.0, "".join(parts))


def mod_ecg_ppg_ptt_wave(theme: str = "terracotta") -> tuple[float, float, str]:
    """Canonical Synchronized Biomedical ECG + PPG Waveform Card with Pulse Transit Time (PTT) & Dicrotic Notch PWA."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="144" height="74" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>',
        '<polyline points="8,24 24,24 28,21 31,24 34,27 36,9 39,29 42,24 52,24 56,20 62,24 86,24 90,21 93,24 96,27 98,9 101,29 104,24 114,24 118,20 124,24 138,24" fill="none" stroke="#1E4668" stroke-width="1.4"/>',
        f'<path d="M 8,56 Q 40,56 46,54 Q 52,37 56,41 Q 62,49 66,47 Q 74,55 86,56 Q 102,56 108,54 Q 114,37 118,41 Q 124,49 128,47 Q 134,55 140,56" fill="none" stroke="{c["accent"]}" stroke-width="1.5"/>',
        '<line x1="36" y1="10" x2="36" y2="62" stroke="#2A7F7D" stroke-width="0.9" stroke-dasharray="2,1.4"/>',
        '<line x1="54" y1="36" x2="54" y2="62" stroke="#2A7F7D" stroke-width="0.9" stroke-dasharray="2,1.4"/>',
        '<line x1="36" y1="60" x2="54" y2="60" stroke="#1C5A58" stroke-width="1.4"/>',
        '<text x="45" y="70" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#1C5A58" text-anchor="middle">PTT</text>',
        '<text x="16" y="14" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="#1E4668" text-anchor="middle">ECG</text>',
        f'<text x="16" y="49" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["accent"]}" text-anchor="middle">PPG</text>',
    ]
    return (148.0, 78.0, "".join(parts))


def mod_bnn_uncertainty_net(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Bayesian Neural Network (BNN) Glyph with Gaussian Weight Distributions on Synapses (U-FaceBP idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="104" height="62" rx="3" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.1"/>']
    l1 = [(22, 18), (22, 33), (22, 48)]
    l2 = [(54, 22), (54, 42)]
    l3 = [(86, 32)]
    for x1, y1 in l1:
        for x2, y2 in l2:
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#94A3B8" stroke-width="0.9"/>')
    for x1, y1 in l2:
        for x2, y2 in l3:
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["dark"]}" stroke-width="1.1"/>')
    # Tiny Gaussian bell curves riding on edges!
    for gx, gy in [(38, 22), (38, 43), (70, 26), (70, 38)]:
        parts.append(f'<path d="M {gx-5},{gy+2} Q {gx},{gy-6} {gx+5},{gy+2}" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.0"/>')
    for nx, ny in l1 + l2 + l3:
        parts.append(f'<circle cx="{nx}" cy="{ny}" r="4.0" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.2"/>')
    parts.append(f'<text x="54" y="59" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">BNN (μ ± σ Uncertainty)</text>')
    return (108.0, 66.0, "".join(parts))


# ---- Epoch Q Grand Finale Harvested Canonical Modules ("他山之石" Expansion: 39 -> 41) ----
def mod_surface_code_lattice(theme: str = "steel") -> tuple[float, float, str]:
    """Canonical Rotated Quantum Surface Code Lattice (Data Qubits + X/Z Stabilizer Plaquettes + Measure Qubits, Nature Willow idiom)."""
    c = _t(theme)
    parts = [f'<rect x="2" y="2" width="112" height="110" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>']
    ox, oy, st = 16.0, 12.0, 16.0
    for r in range(5):
        for ci in range(5):
            x, y = ox + ci * st, oy + r * st
            fc = c["light"] if (r + ci) % 2 == 0 else "#CFEAE7"
            sc = c["dark"] if (r + ci) % 2 == 0 else "#1C5A58"
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{st:.1f}" height="{st:.1f}" fill="{fc}" stroke="{sc}" stroke-width="0.65"/>')
            parts.append(f'<circle cx="{x+st*0.5:.1f}" cy="{y+st*0.5:.1f}" r="2.2" fill="{sc}"/>')
    for r in range(6):
        for ci in range(6):
            parts.append(f'<circle cx="{ox+ci*st:.1f}" cy="{oy+r*st:.1f}" r="2.6" fill="#D99B26" stroke="#7A4F0E" stroke-width="0.75"/>')
    parts.append(f'<text x="58" y="105" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Surface Code QEC Lattice</text>')
    return (116.0, 114.0, "".join(parts))


def mod_semantic_cluster_bars(theme: str = "teal") -> tuple[float, float, str]:
    """Canonical Semantic Clustering & Entropy Reduction Card (Bidirectional NLI Grouping -> True Uncertainty, Nature idiom)."""
    c = _t(theme)
    parts = [
        f'<rect x="2" y="2" width="136" height="68" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.1"/>',
        f'<rect x="8" y="7" width="78" height="54" rx="3.5" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.2" stroke-dasharray="3,1.5"/>',
        '<rect x="13" y="12" width="68" height="11" rx="1.8" fill="#FFFFFF" stroke="#64748B" stroke-width="0.7"/>',
        '<rect x="13" y="28" width="68" height="11" rx="1.8" fill="#FFFFFF" stroke="#64748B" stroke-width="0.7"/>',
        '<rect x="13" y="44" width="68" height="11" rx="1.8" fill="#FFFFFF" stroke="#64748B" stroke-width="0.7"/>',
        f'<text x="47" y="19.5" font-family="Helvetica, Arial, sans-serif" font-size="5.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Answer A (Paraphrase)</text>',
        f'<text x="47" y="35.5" font-family="Helvetica, Arial, sans-serif" font-size="5.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Answer B (Same Mean.)</text>',
        f'<text x="47" y="51.5" font-family="Helvetica, Arial, sans-serif" font-size="5.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Answer C (Entailed)</text>',
        f'<rect x="92" y="13" width="40" height="44" rx="2.5" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.0"/>',
        f'<text x="112" y="31" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">1 Cluster</text>',
        f'<text x="112" y="43" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">H_sem ↓</text>',
    ]
    # Replace H_sem with clean tspan subscript!
    parts[-1] = f'<text x="112" y="43" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">H<tspan dy="1.1" font-size="4.3">sem</tspan><tspan dy="-1.1"> ↓</tspan></text>'
    return (140.0, 72.0, "".join(parts))


# ---- Epoch R Colab-A100 Harvested Canonical Modules (41 -> 44, Frameless Open-Canvas Ready!) ----
def mod_pcm_gst_synapse(theme: str = "amber", framed: bool = False) -> tuple[float, float, str]:
    """Canonical 2.5D Non-Volatile GST Phase-Change Photonic Synapse on Si Waveguide (Nature Photonics idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="128" height="72" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # 2.5D SiO2 cladding slab + Si rib waveguide + GST island + vertical optical write beam
    parts.extend([
        '<polygon points="8,50 26,40 124,40 106,50" fill="#E2E8F0" stroke="#64748B" stroke-width="0.9"/>',
        '<polygon points="8,50 106,50 106,60 8,60" fill="#CBD5E1" stroke="#64748B" stroke-width="0.9"/>',
        '<polygon points="106,50 124,40 124,50 106,60" fill="#94A3B8" stroke="#64748B" stroke-width="0.9"/>',
        '<polygon points="14,42 112,42 116,38 18,38" fill="#4E79A7" stroke="#1B3B5A" stroke-width="0.9"/>',
        '<rect x="14" y="42" width="98" height="5.5" fill="#2B5B84" stroke="#1B3B5A" stroke-width="0.85"/>',
        f'<polygon points="46,38 82,38 86,34 50,34" fill="{c["mid"]}" stroke="{c["dark"]}" stroke-width="0.95"/>',
        f'<rect x="46" y="33.5" width="36" height="5.0" fill="{c["dark"]}" stroke="#7F2F18" stroke-width="0.85"/>',
        '<polygon points="59,7 71,7 67,33 63,33" fill="#F97316" fill-opacity="0.38"/>',
        '<line x1="65" y1="6" x2="65" y2="32" stroke="#C24E2D" stroke-width="1.3"/>',
        '<polygon points="62.5,28 67.5,28 65,33" fill="#C24E2D"/>',
        f'<text x="76" y="16" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="{c["dark"]}">Write pulse</text>',
        '<text x="64" y="70" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#1E293B" text-anchor="middle">GST PCM Photonic Synapse</text>',
    ])
    return (132.0, 76.0, "".join(parts))


def mod_2d_fet_cross_section(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Scaled Top-Gated 2D Semiconductor Monolayer FET Cross-Section (Nature Electronics idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="132" height="78" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<rect x="8" y="58" width="120" height="12" fill="#DCE3EC" stroke="#475569" stroke-width="0.95"/>',
        '<text x="68" y="66.2" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="#1E293B" text-anchor="middle">Si CMOS FEOL Substrate</text>',
        '<rect x="8" y="50" width="120" height="8" fill="#EFF5FA" stroke="#64748B" stroke-width="0.8"/>',
        f'<rect x="12" y="45" width="112" height="5" fill="{c["dark"]}" stroke="{c["dark"]}" stroke-width="0.7"/>',
    ])
    for i in range(11):
        cx = 17.5 + i * 10.1
        parts.append(f'<circle cx="{cx:.1f}" cy="47.5" r="1.4" fill="#CCFBF1"/>')
    parts.extend([
        '<rect x="12" y="24" width="24" height="21" rx="1.5" fill="#D97742" stroke="#7F2F18" stroke-width="0.95"/>',
        '<text x="24" y="36.5" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="#FFFFFF" text-anchor="middle">Source</text>',
        '<rect x="100" y="24" width="24" height="21" rx="1.5" fill="#D97742" stroke="#7F2F18" stroke-width="0.95"/>',
        '<text x="112" y="36.5" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="#FFFFFF" text-anchor="middle">Drain</text>',
        '<rect x="40" y="38" width="56" height="7" fill="#FDE68A" stroke="#92400E" stroke-width="0.85"/>',
        '<text x="68" y="43.5" font-family="Helvetica, Arial, sans-serif" font-size="5.4" font-weight="700" fill="#734C0D" text-anchor="middle">High-κ HfO2</text>',
        '<rect x="46" y="18" width="44" height="20" rx="2" fill="#2B5B84" stroke="#1B3B5A" stroke-width="0.95"/>',
        '<text x="68" y="30" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="#FFFFFF" text-anchor="middle">Top Gate</text>',
        f'<text x="68" y="12.5" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Monolayer 2D FET (t &lt; 1 nm)</text>',
    ])
    return (136.0, 76.0, "".join(parts))


def mod_wafer_die_heatmap(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Circular Silicon Wafer Die-Yield / Q-Factor Heatmap (Nature Photonics Si3N4 Foundry idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="106" height="94" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    cx, cy, r = 48.0, 44.0, 36.0
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#F8FAFC" stroke="#334155" stroke-width="1.2"/>')
    # 5x5 die cells clipped inside wafer circle with realistic Q/yield palette
    colors_grid = [
        ["", "#2E9E76", "#3BB273", "#2E9E76", ""],
        ["#248A82", "#3BB273", "#64C662", "#248A82", "#2E9E76"],
        ["#3BB273", "#64C662", "#1B6B93", "#2E9E76", "#3BB273"],
        ["#248A82", "#1B6B93", "#2E9E76", "#3BB273", "#248A82"],
        ["", "#1B6B93", "#248A82", "#2E9E76", ""],
    ]
    cell = 11.4
    ox, oy = cx - 2.5 * cell, cy - 2.5 * cell
    for ri in range(5):
        for ci in range(5):
            col = colors_grid[ri][ci]
            if not col:
                continue
            parts.append(f'<rect x="{ox+ci*cell:.1f}" y="{oy+ri*cell:.1f}" width="{cell-0.8:.1f}" height="{cell-0.8:.1f}" fill="{col}" stroke="#FFFFFF" stroke-width="0.6"/>')
    # Compact colorbar on right
    for k, col in enumerate(["#64C662", "#3BB273", "#2E9E76", "#248A82", "#1B6B93"]):
        parts.append(f'<rect x="91" y="{16+k*11:.1f}" width="6" height="11" fill="{col}"/>')
    parts.append('<rect x="91" y="16" width="6" height="55" fill="none" stroke="#334155" stroke-width="0.6"/>')
    parts.append('<text x="94" y="13" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#1E293B" text-anchor="middle">High</text>')
    parts.append('<text x="94" y="78" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#1E293B" text-anchor="middle">Low</text>')
    parts.append(f'<text x="55" y="90" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Wafer Die-Map (Q / Yield)</text>')
    return (110.0, 96.0, "".join(parts))


# ---- Epoch S Colab-A100 Harvested Canonical Modules (44 -> 47, Frameless Open-Canvas Ready!) ----
def mod_driving_trajectory_scene(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Multi-Lane Top-Down Autonomous Driving Planning Scene (Diverse Multi-Mode Trajectories, IEEE TPAMI idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="128" height="68" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<rect x="6" y="8" width="120" height="54" rx="3" fill="#EDF2F7" stroke="#94A3B8" stroke-width="0.9"/>',
        '<line x1="8" y1="26" x2="124" y2="26" stroke="#94A3B8" stroke-width="0.8" stroke-dasharray="4,3"/>',
        '<line x1="8" y1="44" x2="124" y2="44" stroke="#94A3B8" stroke-width="0.8" stroke-dasharray="4,3"/>',
        '<rect x="14" y="30" width="18" height="10" rx="2.5" fill="#1B3B5A" stroke="#0F172A" stroke-width="0.8"/>',
        '<rect x="74" y="30" width="16" height="10" rx="2" fill="#94A3B8" stroke="#475569" stroke-width="0.8"/>',
        f'<path d="M 32 35 C 52 35, 58 17, 118 17" fill="none" stroke="{c["dark"]}" stroke-width="1.8"/>',
        '<path d="M 32 35 L 66 35" fill="none" stroke="#2B5B84" stroke-width="1.6"/>',
        '<path d="M 32 35 C 54 35, 60 53, 112 53" fill="none" stroke="#6E4B8A" stroke-width="1.6"/>',
        f'<text x="66" y="69" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Multi-Mode Trajectory Scene</text>',
    ])
    return (132.0, 74.0, "".join(parts))


def mod_cortical_brain_parcel(theme: str = "steel", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Parcellated Lateral Cortical Hemisphere + ROI Functional Zones (ICLR / Nature Neuroimaging idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="104" height="78" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<path d="M 16 42 C 12 18, 34 6, 58 8 C 82 10, 92 26, 86 44 C 80 58, 60 58, 46 53 C 34 60, 18 54, 16 42 Z" fill="#EFF5FA" stroke="#1B3B5A" stroke-width="1.4"/>',
        '<path d="M 20 40 C 18 22, 36 12, 48 13 L 46 36 Z" fill="#93B4D2" fill-opacity="0.78" stroke="#334155" stroke-width="0.7"/>',
        '<path d="M 48 13 C 62 12, 78 18, 82 32 L 56 36 Z" fill="#7EC8C3" fill-opacity="0.78" stroke="#334155" stroke-width="0.7"/>',
        '<path d="M 56 36 L 82 32 C 84 46, 70 54, 54 52 Z" fill="#F2C97D" fill-opacity="0.78" stroke="#334155" stroke-width="0.7"/>',
        '<path d="M 21 41 L 52 37 L 52 52 C 36 56, 24 51, 21 41 Z" fill="#E8A28B" fill-opacity="0.78" stroke="#334155" stroke-width="0.7"/>',
        f'<text x="54" y="72" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Parcellated Cortical ROIs</text>',
    ])
    return (108.0, 78.0, "".join(parts))


def mod_client_clique_graph(theme: str = "vermilion", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Relational Client Similarity Graph highlighting Dense Coordinated Clique vs Sparse Benign Nodes (ICLR FedGraph idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="116" height="74" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    b_pts = [(18, 20), (38, 14), (22, 46), (44, 56), (68, 58)]
    m_pts = [(74, 22), (96, 18), (102, 36), (80, 38)]
    parts.append('<ellipse cx="88" cy="28" rx="22" ry="15" fill="#FAD7CC" stroke="#C24E2D" stroke-width="1.1" stroke-dasharray="3,2"/>')
    for i, j in [(0, 1), (0, 2), (2, 3), (3, 4), (1, 3)]:
        parts.append(f'<line x1="{b_pts[i][0]}" y1="{b_pts[i][1]}" x2="{b_pts[j][0]}" y2="{b_pts[j][1]}" stroke="#5D8BB3" stroke-width="1.1"/>')
    for i in range(4):
        for j in range(i + 1, 4):
            parts.append(f'<line x1="{m_pts[i][0]}" y1="{m_pts[i][1]}" x2="{m_pts[j][0]}" y2="{m_pts[j][1]}" stroke="#C24E2D" stroke-width="1.8"/>')
    for px, py in b_pts:
        parts.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="#2B5B84" stroke="#FFFFFF" stroke-width="0.9"/>')
    for px, py in m_pts:
        parts.append(f'<polygon points="{px},{py-5} {px-4.8},{py+3.8} {px+4.8},{py+3.8}" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.8"/>')
    parts.append(f'<text x="60" y="71" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Relational Client Clique Graph</text>')
    return (120.0, 76.0, "".join(parts))


# ---- Epoch T Colab-A100 Harvested Canonical Modules (47 -> 50, Frameless Open-Canvas Ready!) ----
def mod_crystal_unit_cell(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical 2.5D Crystallographic Unit Cell with Coordination Octahedron (Nature GNoME / Materials idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="96" height="92" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<rect x="30" y="14" width="52" height="52" fill="#F8FAFC" stroke="#94A3B8" stroke-width="0.85" stroke-dasharray="2.5,1.8"/>',
        '<line x1="16" y1="26" x2="30" y2="14" stroke="#64748B" stroke-width="0.85"/>',
        '<line x1="68" y1="26" x2="82" y2="14" stroke="#64748B" stroke-width="0.85"/>',
        '<line x1="16" y1="78" x2="30" y2="66" stroke="#64748B" stroke-width="0.85"/>',
        '<line x1="68" y1="78" x2="82" y2="66" stroke="#64748B" stroke-width="0.85"/>',
        '<rect x="16" y="26" width="52" height="52" fill="none" stroke="#334155" stroke-width="1.15"/>',
        f'<polygon points="49,26 30,47 49,68 68,47" fill="{c["light"]}" fill-opacity="0.82" stroke="{c["dark"]}" stroke-width="1.15"/>',
        f'<line x1="30" y1="47" x2="68" y2="47" stroke="{c["dark"]}" stroke-width="0.8"/>',
        f'<line x1="49" y1="26" x2="49" y2="68" stroke="{c["dark"]}" stroke-width="0.8"/>',
        '<circle cx="49" cy="26" r="4.0" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.7"/>',
        '<circle cx="49" cy="68" r="4.0" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.7"/>',
        '<circle cx="30" cy="47" r="4.0" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.7"/>',
        '<circle cx="68" cy="47" r="4.0" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.7"/>',
        '<circle cx="49" cy="47" r="6.2" fill="#1B3B5A" stroke="#FFFFFF" stroke-width="0.9"/>',
        f'<text x="49" y="90" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Crystal Unit Cell</text>',
    ])
    return (100.0, 96.0, "".join(parts))


def mod_atom_tweezer_zones(theme: str = "steel", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Zoned Reconfigurable Neutral-Atom Optical-Tweezer Processor (Storage / Entangling / Readout, Nature idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="144" height="68" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<rect x="6" y="8" width="40" height="48" rx="3" fill="#EFF5FA" stroke="#93B4D2" stroke-width="0.9"/>',
        '<rect x="54" y="8" width="48" height="48" rx="3" fill="#EEF7F6" stroke="#7EC8C3" stroke-width="0.9"/>',
        '<rect x="110" y="8" width="32" height="48" rx="3" fill="#FCF7EC" stroke="#E5C07B" stroke-width="0.9"/>',
    ])
    for ri in range(3):
        for ci in range(3):
            parts.append(f'<circle cx="{15+ci*10}" cy="{20+ri*12}" r="2.6" fill="#2B5B84"/>')
    for ri in range(3):
        for ci in range(2):
            px, py = 65 + ci * 22, 20 + ri * 12
            parts.append(f'<ellipse cx="{px+3}" cy="{py}" rx="7.2" ry="4.0" fill="#FDE68A" fill-opacity="0.65" stroke="#B47B1B" stroke-width="0.65"/>')
            parts.append(f'<circle cx="{px}" cy="{py}" r="2.4" fill="#2B5B84"/>')
            parts.append(f'<circle cx="{px+6}" cy="{py}" r="2.4" fill="#C24E2D"/>')
    for ri in range(3):
        parts.append(f'<circle cx="126" cy="{20+ri*12}" r="3.2" fill="#B47B1B" stroke="#FDE68A" stroke-width="1.2"/>')
    parts.extend([
        '<text x="26" y="15" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#1B3B5A" text-anchor="middle">Storage</text>',
        '<text x="78" y="15" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#144D4C" text-anchor="middle">Entangling</text>',
        '<text x="126" y="15" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#734C0D" text-anchor="middle">Readout</text>',
        f'<text x="74" y="67" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Zoned Atom-Array QPU</text>',
    ])
    return (148.0, 72.0, "".join(parts))


def mod_hall_bar_magnetometry(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Epitaxial Hall-Bar Magneto-Transport + Vector Magnetometry Device (Nature Electronics Spintronics idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="128" height="72" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<polygon points="10,56 106,56 120,44 24,44" fill="#DCE6F1" stroke="#64748B" stroke-width="0.9"/>',
        '<polygon points="10,56 106,56 106,63 10,63" fill="#94A3B8" stroke="#475569" stroke-width="0.85"/>',
        f'<rect x="20" y="30" width="84" height="12" rx="1.5" fill="{c["dark"]}" stroke="#0F4C5C" stroke-width="0.9"/>',
        f'<rect x="56" y="16" width="12" height="40" rx="1.5" fill="{c["mid"]}" stroke="#0F4C5C" stroke-width="0.9"/>',
        '<rect x="16" y="31" width="9" height="10" rx="1" fill="#F2C97D" stroke="#92400E" stroke-width="0.8"/>',
        '<rect x="99" y="31" width="9" height="10" rx="1" fill="#F2C97D" stroke="#92400E" stroke-width="0.8"/>',
        '<rect x="57" y="12" width="10" height="9" rx="1" fill="#F2C97D" stroke="#92400E" stroke-width="0.8"/>',
        '<rect x="57" y="51" width="10" height="9" rx="1" fill="#F2C97D" stroke="#92400E" stroke-width="0.8"/>',
        f'<text x="66" y="72" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Hall-Bar Magneto-Transport</text>',
    ])
    return (132.0, 76.0, "".join(parts))


# ---- Epoch U Colab-A100 72-Paper Finale Harvested Canonical Modules (50 -> 53, Frameless Open-Canvas Ready!) ----
def mod_venn_paradigm_fusion(theme: str = "steel", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Overlapping Venn Capability Fusion Diagram (Nature Med-PaLM multi-technique alignment idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="112" height="86" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<circle cx="58" cy="30" r="22" fill="#E8A28B" fill-opacity="0.58" stroke="#C24E2D" stroke-width="0.9"/>',
        '<circle cx="40" cy="48" r="20" fill="#7EC8C3" fill-opacity="0.58" stroke="#1D6F6C" stroke-width="0.9"/>',
        '<circle cx="74" cy="48" r="20" fill="#F2C97D" fill-opacity="0.58" stroke="#B47B1B" stroke-width="0.9"/>',
        '<circle cx="58" cy="60" r="18" fill="#93B4D2" fill-opacity="0.58" stroke="#2B5B84" stroke-width="0.9"/>',
        '<text x="58" y="21" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="#7F2F18" text-anchor="middle">Base LLM</text>',
        '<text x="31" y="50" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#144D4C" text-anchor="middle">Prompt</text>',
        '<text x="83" y="50" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#734C0D" text-anchor="middle">Instruct</text>',
        '<text x="58" y="68" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#1B3B5A" text-anchor="middle">IPT Align</text>',
        f'<text x="58" y="85" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Paradigm Fusion Venn</text>',
    ])
    return (116.0, 90.0, "".join(parts))


def mod_inflection_timeline(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Exponential-Inflection Historical Evolution Timeline (Pre-Era flat -> Modern boom slope, IEEE TPAMI idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="144" height="68" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.extend([
        '<path d="M 10 52 L 78 48 L 136 14" fill="none" stroke="#1E293B" stroke-width="1.6"/>',
        '<polygon points="133,12 140,12 137,18" fill="#1E293B"/>',
        '<line x1="78" y1="8" x2="78" y2="58" stroke="#94A3B8" stroke-width="0.9" stroke-dasharray="3,2"/>',
        '<circle cx="24" cy="51" r="3.2" fill="#2B5B84" stroke="#FFFFFF" stroke-width="0.7"/>',
        '<circle cx="52" cy="49.5" r="3.2" fill="#2B5B84" stroke="#FFFFFF" stroke-width="0.7"/>',
        f'<circle cx="78" cy="48" r="3.6" fill="{c["dark"]}" stroke="#FFFFFF" stroke-width="0.8"/>',
        '<circle cx="106" cy="31.5" r="3.6" fill="#B47B1B" stroke="#FFFFFF" stroke-width="0.8"/>',
        '<circle cx="128" cy="18.8" r="3.8" fill="#C24E2D" stroke="#FFFFFF" stroke-width="0.8"/>',
        '<text x="42" y="17" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="#1B3B5A" text-anchor="middle">Pre-LLM Era</text>',
        f'<text x="108" y="12" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["dark"]}" text-anchor="middle">LLM Agent Boom</text>',
        f'<text x="74" y="66" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Inflection Evolution Timeline</text>',
    ])
    return (148.0, 72.0, "".join(parts))


def mod_factor_graph_vio(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Canonical Probabilistic Factor Graph with Neural Prior Factor (IEEE TIM/Robotics VIO SLAM idiom)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="2" y="2" width="136" height="72" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    xs = [24, 68, 112]
    for i in range(2):
        mx = (xs[i] + xs[i + 1]) // 2
        parts.append(f'<line x1="{xs[i]+10}" y1="30" x2="{xs[i+1]-10}" y2="30" stroke="#2B5B84" stroke-width="1.3"/>')
        parts.append(f'<rect x="{mx-10}" y="24" width="20" height="12" rx="1.8" fill="#EFF5FA" stroke="#2B5B84" stroke-width="0.9"/>')
        parts.append(f'<text x="{mx}" y="32" font-family="Helvetica, Arial, sans-serif" font-size="5.2" font-weight="700" fill="#1B3B5A" text-anchor="middle">IMU</text>')
    for idx, x in enumerate(xs):
        parts.append(f'<line x1="{x}" y1="14" x2="{x}" y2="20" stroke="#C24E2D" stroke-width="1.0" stroke-dasharray="2,1.5"/>')
        parts.append(f'<rect x="{x-8}" y="5" width="16" height="9" rx="1.5" fill="#FDF3EF" stroke="#C24E2D" stroke-width="0.8"/>')
        parts.append(f'<text x="{x}" y="11.5" font-family="Helvetica, Arial, sans-serif" font-size="4.8" font-weight="700" fill="#9C4228" text-anchor="middle">Vis</text>')
        parts.append(f'<circle cx="{x}" cy="30" r="10" fill="#FFFFFF" stroke="#1B3B5A" stroke-width="1.3"/>')
        parts.append(f'<text x="{x}" y="32" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="#0F172A" text-anchor="middle">x{idx},b{idx}</text>')
    parts.append(f'<rect x="34" y="52" width="88" height="14" rx="2.5" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.1"/>')
    parts.append(f'<text x="78" y="61" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Neural Bias Prior Factor</text>')
    for x in xs[1:]:
        parts.append(f'<line x1="{x}" y1="40" x2="{x}" y2="52" stroke="{c["dark"]}" stroke-width="1.3"/>')
        parts.append(f'<polygon points="{x},41 {x+4},45 {x},49 {x-4},45" fill="{c["dark"]}"/>')
    return (140.0, 72.0, "".join(parts))


# ==============================================================================
# v3.1 High-Density Real-Structure Chip & Neural Architecture Modules (53 -> 61)
# True transistor/crossbar/router/systolic/attention/DiT/FPN/MoE circuit & tensor
# schematics — replaces simplistic rounded-box conceptual placeholders!
# ==============================================================================

def mod_6t_sram_cim_cell(theme: str = "steel", framed: bool = False, readout_label: str = "ADC") -> tuple[float, float, str]:
    """High-density 6T-SRAM / Compute-in-Memory Bitcell Array with WL, BL/BLB, cross-coupled latches & ADC/TIA readout."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="153" height="99" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Horizontal Wordlines (WL0..WL3) + left WL Driver strips
    wl_ys = [18, 35, 52, 69]
    for i, wy in enumerate(wl_ys):
        parts.append(f'<rect x="4" y="{wy-5}" width="16" height="10" rx="1.2" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.9"/>')
        parts.append(f'<line x1="20" y1="{wy}" x2="146" y2="{wy}" stroke="{c["dark"]}" stroke-width="1.05"/>')
        parts.append(f'<text x="12" y="{wy+2.3}" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">WL{i}</text>')
    # Complementary Bitline pairs (BL / BLB) for 4 columns
    col_xs = [36, 66, 96, 126]
    for j, cx in enumerate(col_xs):
        parts.append(f'<line x1="{cx-5}" y1="8" x2="{cx-5}" y2="82" stroke="{c["mid"]}" stroke-width="0.95"/>')
        parts.append(f'<line x1="{cx+5}" y1="8" x2="{cx+5}" y2="82" stroke="{c["accent"]}" stroke-width="0.95" stroke-dasharray="2.4,1.2"/>')
        # 6T Bitcells at each (WL, BL) intersection with internal cross-coupled inverter symbol
        for i, wy in enumerate(wl_ys):
            active = (i + j) % 2 == 0
            fill = c["pale"] if active else "#FFFFFF"
            parts.append(f'<rect x="{cx-9}" y="{wy-5.5}" width="18" height="11" rx="1.2" fill="{fill}" stroke="{c["dark"]}" stroke-width="0.8"/>')
            # Tiny cross-coupled inverter X + access pass-gate ticks
            parts.append(f'<line x1="{cx-4.5}" y1="{wy-2.5}" x2="{cx+4.5}" y2="{wy+2.5}" stroke="{c["dark"]}" stroke-width="0.65"/>')
            parts.append(f'<line x1="{cx-4.5}" y1="{wy+2.5}" x2="{cx+4.5}" y2="{wy-2.5}" stroke="{c["accent"] if active else c["mid"]}" stroke-width="0.65"/>')
            parts.append(f'<circle cx="{cx}" cy="{wy}" r="1.4" fill="{c["accent"] if active else c["dark"]}"/>')
        # Bottom Sense Amplifier / SAR-ADC or Analogue TIA triangle
        parts.append(f'<polygon points="{cx-10.5},82 {cx+10.5},82 {cx},97" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.95"/>')
        parts.append(f'<text x="{cx}" y="87.8" font-family="Helvetica, Arial, sans-serif" font-size="4.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{readout_label}</text>')
    # Top BL/BLB header ticks
    parts.append(f'<text x="31" y="6.5" font-family="Helvetica, Arial, sans-serif" font-size="5.5" font-weight="700" fill="{c["mid"]}" text-anchor="middle">BL</text>')
    parts.append(f'<text x="41" y="6.5" font-family="Helvetica, Arial, sans-serif" font-size="5.5" font-weight="700" fill="{c["accent"]}" text-anchor="middle">BLB</text>')
    return (156.0, 100.0, "".join(parts))


def mod_noc_5port_router(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Authentic 5-Port Wormhole NoC Router: Input VC FIFOs -> RC/VA/SA Control -> 5x5 Crossbar Matrix."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="157" height="99" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Left: 5 Input Port Virtual-Channel FIFO Buffers (N, S, E, W, L)
    ports = ["N", "S", "E", "W", "L"]
    ys = [15, 31, 47, 63, 79]
    for idx, (pt, y) in enumerate(zip(ports, ys)):
        # 4-slot FIFO queue
        for slot in range(4):
            sx = 12 + slot * 7.5
            occ = slot < (3 if idx in (0, 2, 4) else 2)
            sf = c["light"] if occ else "#FFFFFF"
            parts.append(f'<rect x="{sx}" y="{y-4.8}" width="7.2" height="9.6" fill="{sf}" stroke="{c["dark"]}" stroke-width="0.7"/>')
        parts.append(f'<text x="6.5" y="{y+2.2}" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{pt}</text>')
    # Top Control Plane: RC -> VA -> SA pipeline
    for bx, lbl in [(52, "RC"), (77, "VA"), (102, "SA")]:
        parts.append(f'<rect x="{bx}" y="3.5" width="20" height="10" rx="1.6" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.9"/>')
        parts.append(f'<text x="{bx+10}" y="10.4" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle">{lbl}</text>')
    parts.append(f'<line x1="72" y1="8.5" x2="77" y2="8.5" stroke="{c["accent"]}" stroke-width="0.9"/>')
    parts.append(f'<line x1="97" y1="8.5" x2="102" y2="8.5" stroke="{c["accent"]}" stroke-width="0.9"/>')
    parts.append(f'<line x1="112" y1="13.5" x2="112" y2="21" stroke="{c["accent"]}" stroke-width="0.9" stroke-dasharray="2,1.2"/>')
    # Right: 5x5 Crossbar Switch Matrix
    cbx0, cby0, cbw, cbh = 62, 21, 70, 68
    parts.append(f'<rect x="{cbx0}" y="{cby0}" width="{cbw}" height="{cbh}" rx="2.0" fill="{c["pale"]}" fill-opacity="0.75" stroke="{c["dark"]}" stroke-width="1.05"/>')
    col_xs = [70, 84, 98, 112, 126]
    active_cross = {(0, 2), (1, 0), (2, 4), (3, 1), (4, 3)}
    for j, cx in enumerate(col_xs):
        parts.append(f'<line x1="{cx}" y1="{cby0}" x2="{cx}" y2="{cby0+cbh+8}" stroke="{c["dark"]}" stroke-width="0.95"/>')
        parts.append(f'<text x="{cx}" y="{cby0+cbh+14}" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{ports[j]}</text>')
    for i, y in enumerate(ys):
        row_y = cby0 + 8 + i * 13.0
        parts.append(f'<line x1="42" y1="{y}" x2="{cbx0}" y2="{row_y}" stroke="{c["mid"]}" stroke-width="0.85"/>')
        parts.append(f'<line x1="{cbx0}" y1="{row_y}" x2="{cbx0+cbw}" y2="{row_y}" stroke="{c["mid"]}" stroke-width="0.85"/>')
        for j, cx in enumerate(col_xs):
            if (i, j) in active_cross:
                parts.append(f'<circle cx="{cx}" cy="{row_y}" r="3.1" fill="{c["accent"]}" stroke="#FFFFFF" stroke-width="0.7"/>')
            else:
                parts.append(f'<circle cx="{cx}" cy="{row_y}" r="1.4" fill="#FFFFFF" stroke="{c["mid"]}" stroke-width="0.6"/>')
    # Right output arrow bundle
    for i, row_y in enumerate([cby0 + 8 + k * 13.0 for k in range(5)]):
        parts.append(f'<line x1="{cbx0+cbw}" y1="{row_y}" x2="149" y2="{row_y}" stroke="{c["dark"]}" stroke-width="1.05"/>')
        parts.append(f'<polygon points="148,{row_y-2.2} 153,{row_y} 148,{row_y+2.2}" fill="{c["dark"]}"/>')
    return (158.0, 105.0, "".join(parts))


def mod_systolic_pe_array(theme: str = "steel", rows: int = 4, cols: int = 4, framed: bool = False) -> tuple[float, float, str]:
    """High-density Weight-Stationary Systolic MAC Array with activation/psum streams & bottom accumulator bank."""
    c = _t(theme)
    parts: list[str] = []
    w_tot, h_tot = 152.0, 108.0
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="{w_tot-3}" height="{h_tot-3}" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    x0, y0 = 28.0, 14.0
    dx, dy = 26.0, 19.0
    pe_w, pe_h = 18.0, 13.0
    # Left skewed activation inputs + right throughput arrows
    for r in range(rows):
        cy = y0 + r * dy + pe_h * 0.5
        parts.append(f'<line x1="6" y1="{cy}" x2="{x0-1}" y2="{cy}" stroke="{c["accent"]}" stroke-width="1.1"/>')
        parts.append(f'<polygon points="{x0-3.5},{cy-2.2} {x0},{cy} {x0-3.5},{cy+2.2}" fill="{c["accent"]}"/>')
        parts.append(f'<text x="11" y="{cy-2.5}" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["accent"]}">x{r}</text>')
    # Top weight preload lines & bottom accumulator banks
    for col in range(cols):
        cx = x0 + col * dx + pe_w * 0.5
        parts.append(f'<line x1="{cx}" y1="3" x2="{cx}" y2="{y0-1}" stroke="{c["mid"]}" stroke-width="1.0"/>')
        parts.append(f'<polygon points="{cx-2.1},{y0-3.5} {cx},{y0} {cx+2.1},{y0-3.5}" fill="{c["mid"]}"/>')
        # Accumulator register at bottom
        ay = y0 + rows * dy + 2.5
        parts.append(f'<rect x="{x0+col*dx}" y="{ay}" width="{pe_w}" height="10.5" rx="1.6" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.9"/>')
        parts.append(f'<text x="{cx}" y="{ay+7.3}" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">ACC</text>')
    # PE Grid with inter-PE links & MAC ×/+ glyphs
    for r in range(rows):
        for col in range(cols):
            px = x0 + col * dx
            py = y0 + r * dy
            wave = (r + col) <= 3
            pf = c["pale"] if wave else "#FFFFFF"
            ps = c["dark"] if wave else c["mid"]
            parts.append(f'<rect x="{px}" y="{py}" width="{pe_w}" height="{pe_h}" rx="1.8" fill="{pf}" stroke="{ps}" stroke-width="0.95"/>')
            # Internal MAC icon
            parts.append(f'<circle cx="{px+5.8}" cy="{py+6.5}" r="3.4" fill="{c["accent_light"] if wave else "#F8FAFC"}" stroke="{c["accent"] if wave else c["mid"]}" stroke-width="0.7"/>')
            parts.append(f'<text x="{px+5.8}" y="{py+8.5}" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="{c["accent"] if wave else c["mid"]}" text-anchor="middle">×</text>')
            parts.append(f'<text x="{px+13.2}" y="{py+8.5}" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">+</text>')
            # Horizontal east wire
            if col < cols - 1:
                parts.append(f'<line x1="{px+pe_w}" y1="{py+pe_h*0.5}" x2="{px+dx}" y2="{py+pe_h*0.5}" stroke="{c["accent"]}" stroke-width="0.95"/>')
            # Vertical south psum wire
            parts.append(f'<line x1="{px+pe_w*0.5}" y1="{py+pe_h}" x2="{px+pe_w*0.5}" y2="{py+dy}" stroke="{c["dark"]}" stroke-width="0.95"/>')
    return (w_tot, h_tot, "".join(parts))


def mod_flash_attention_tiled_core(theme: str = "steel", framed: bool = False) -> tuple[float, float, str]:
    """Authentic Tiled FlashAttention / MHSA Engine: Q/K/V Tensor Slabs -> Tiled Score Heatmap -> Online Softmax -> xV + Residual Skip."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="165" height="87" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Q, K, V projected thin 3D tensor slabs on left
    for idx, (lbl, y, col) in enumerate([("Q", 14, c["dark"]), ("K", 36, c["mid"]), ("V", 58, c["accent"])]):
        parts.append(f'<polygon points="10,{y} 24,{y} 28,{y-3} 14,{y-3}" fill="{col}" fill-opacity="0.35" stroke="{col}" stroke-width="0.7"/>')
        parts.append(f'<rect x="10" y="{y}" width="14" height="14" rx="1.2" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.0"/>')
        parts.append(f'<text x="17" y="{y+9.5}" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{col}" text-anchor="middle">{lbl}</text>')
    # Wires Q, K -> MatMul QK^T
    parts.append(f'<path d="M 24 21 L 42 21 L 42 32" fill="none" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.append(f'<path d="M 24 43 L 42 43 L 42 38" fill="none" stroke="{c["mid"]}" stroke-width="1.0"/>')
    # Tiled SRAM QK^T 4x4 causal score heatmap grid
    gx0, gy0, cell = 48, 16, 7.2
    intens = [
        [0.9, 0.0, 0.0, 0.0],
        [0.6, 0.85, 0.0, 0.0],
        [0.45, 0.35, 0.88, 0.0],
        [0.72, 0.25, 0.50, 0.95],
    ]
    for r in range(4):
        for col_i in range(4):
            v = intens[r][col_i]
            fc = c["dark"] if v > 0.7 else (c["mid"] if v > 0.35 else (c["light"] if v > 0.05 else "#F8FAFC"))
            parts.append(f'<rect x="{gx0+col_i*cell}" y="{gy0+r*cell}" width="{cell-0.8}" height="{cell-0.8}" fill="{fc}" stroke="#FFFFFF" stroke-width="0.5"/>')
    parts.append(f'<rect x="{gx0-1}" y="{gy0-1}" width="{cell*4+1.2}" height="{cell*4+1.2}" fill="none" stroke="{c["dark"]}" stroke-width="0.95"/>')
    parts.append(f'<text x="{gx0+cell*2}" y="{gy0+cell*4+8.5}" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Tiled QKᵀ</text>')
    # Arrow -> Online Softmax bar strip
    parts.append(f'<line x1="{gx0+cell*4+1}" y1="30" x2="88" y2="30" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<rect x="88" y="16" width="22" height="28" rx="2.0" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.0"/>')
    # Probability bars inside Softmax
    for k, bw in enumerate([14, 7, 17, 10]):
        parts.append(f'<rect x="91" y="{20+k*5.5}" width="{bw}" height="3.2" rx="0.8" fill="{c["accent"]}"/>')
    parts.append(f'<text x="99" y="52.5" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["accent"]}" text-anchor="middle">Softmax</text>')
    # Multiply node with V highway
    parts.append(f'<line x1="110" y1="30" x2="124" y2="30" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<path d="M 24 65 L 130 65 L 130 37" fill="none" stroke="{c["accent"]}" stroke-width="1.1"/>')
    parts.append(f'<circle cx="130" cy="30" r="6.2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<text x="130" y="32.5" font-family="Helvetica, Arial, sans-serif" font-size="8.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">×</text>')
    # Output O tensor slab + curved residual skip highway across top
    parts.append(f'<line x1="136.2" y1="30" x2="146" y2="30" stroke="{c["dark"]}" stroke-width="1.1"/>')
    parts.append(f'<rect x="146" y="18" width="14" height="24" rx="1.4" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<text x="153" y="32.5" font-family="Helvetica, Arial, sans-serif" font-size="7.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">O</text>')
    # Residual skip curve
    parts.append(f'<path d="M 16 10 Q 84 1 153 15" fill="none" stroke="{c["mid"]}" stroke-width="0.95" stroke-dasharray="2.6,1.4"/>')
    return (168.0, 82.0, "".join(parts))


def mod_dit_adaln_transformer_block(theme: str = "teal", framed: bool = False) -> tuple[float, float, str]:
    """Authentic Modern Transformer / DiT Block: adaLN-Zero conditioning gates (γ,β,α) + MHSA + SwiGLU MLP + explicit residual rails."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="117" height="127" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Vertical main trunk at x=62; residual skip bypass rail on left at x=16; conditioning bus on right at x=104
    parts.append(f'<line x1="62" y1="6" x2="62" y2="122" stroke="{c["dark"]}" stroke-width="1.1"/>')
    # Conditioning input (t, c) rail on right feeding γ,β,α
    parts.append(f'<line x1="104" y1="18" x2="104" y2="108" stroke="{c["accent"]}" stroke-width="1.15"/>')
    parts.append(f'<rect x="92" y="4" width="24" height="14" rx="2.0" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.95"/>')
    parts.append(f'<text x="104" y="13.2" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["accent"]}" text-anchor="middle">t, c</text>')
    # Stage 1: Norm -> MHSA -> Scale(α1) -> Residual (+)
    stages = [
        (22, 12, c["pale"], c["mid"], "adaLN-1", True),
        (39, 15, c["light"], c["dark"], "RoPE MHSA", False),
        (72, 12, c["pale"], c["mid"], "adaLN-2", True),
        (89, 15, c["light"], c["dark"], "SwiGLU FFN", False),
    ]
    for y, h, fc, sc, lbl, has_cond in stages:
        parts.append(f'<rect x="33" y="{y}" width="58" height="{h}" rx="2.0" fill="{fc}" stroke="{sc}" stroke-width="1.0"/>')
        parts.append(f'<text x="62" y="{y+h*0.64}" font-family="Helvetica, Arial, sans-serif" font-size="6.5" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{lbl}</text>')
        if has_cond:
            parts.append(f'<line x1="104" y1="{y+h*0.5}" x2="91" y2="{y+h*0.5}" stroke="{c["accent"]}" stroke-width="0.95"/>')
            parts.append(f'<circle cx="91" cy="{y+h*0.5}" r="1.8" fill="{c["accent"]}"/>')
    # Two Residual (+) nodes with skip rails on left + α-gate taps from right
    for y_start, y_add in [(14, 62), (66, 114)]:
        parts.append(f'<path d="M 62 {y_start} L 16 {y_start} L 16 {y_add} L 56 {y_add}" fill="none" stroke="{c["dark"]}" stroke-width="1.0"/>')
        parts.append(f'<circle cx="62" cy="{y_add}" r="5.2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.05"/>')
        parts.append(f'<text x="62" y="{y_add+2.4}" font-family="Helvetica, Arial, sans-serif" font-size="8.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">+</text>')
        parts.append(f'<line x1="104" y1="{y_add}" x2="67.5" y2="{y_add}" stroke="{c["accent"]}" stroke-width="0.9" stroke-dasharray="2.2,1.2"/>')
        parts.append(f'<text x="86" y="{y_add-2.5}" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["accent"]}" text-anchor="middle">×α</text>')
    return (120.0, 128.0, "".join(parts))


def mod_multiscale_conv_fpn_backbone(theme: str = "steel", framed: bool = False) -> tuple[float, float, str]:
    """Authentic Multi-Scale ConvNeXt/ResNet Feature Pyramid Network (FPN) with 3D stacked slabs & 1x1 lateral skip bridges."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="157" height="95" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Bottom-up Encoder pyramid (left column: wide -> narrow, shallow -> deep)
    enc = [(16, 66, 36, 14, c["light"], "C2"), (22, 46, 28, 13, c["mid"], "C3"), (28, 27, 22, 12, c["dark"], "C4"), (33, 10, 16, 11, c["ink"], "C5")]
    for x, y, w, h, fc, lbl in enc:
        # 3D isometric depth bevel
        parts.append(f'<polygon points="{x},{y} {x+w},{y} {x+w+5},{y-4} {x+5},{y-4}" fill="{fc}" fill-opacity="0.45" stroke="{c["dark"]}" stroke-width="0.7"/>')
        parts.append(f'<polygon points="{x+w},{y} {x+w+5},{y-4} {x+w+5},{y+h-4} {x+w},{y+h}" fill="{fc}" fill-opacity="0.72" stroke="{c["dark"]}" stroke-width="0.7"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fc}" fill-opacity="0.28" stroke="{c["dark"]}" stroke-width="0.95"/>')
        parts.append(f'<text x="{x+w*0.5}" y="{y+h*0.70}" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">{lbl}</text>')
    # Top-down Decoder pyramid (right column) + 1x1 lateral bridges + (+) fusion nodes
    dec = [(104, 66, 36, 14, "P2"), (108, 46, 28, 13, "P3"), (111, 27, 22, 12, "P4"), (114, 10, 16, 11, "P5")]
    for idx, ((ex, ey, ew, eh, _, _), (dx, dy, dw, dh, plbl)) in enumerate(zip(enc, dec)):
        # Lateral 1x1 conv skip line
        ym = ey + eh * 0.5
        parts.append(f'<line x1="{ex+ew+5}" y1="{ym}" x2="{dx-12}" y2="{ym}" stroke="{c["accent"]}" stroke-width="1.0"/>')
        parts.append(f'<circle cx="{dx-8}" cy="{ym}" r="4.0" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.85"/>')
        parts.append(f'<text x="{dx-8}" y="{ym+2.1}" font-family="Helvetica, Arial, sans-serif" font-size="6.5" font-weight="700" fill="{c["accent"]}" text-anchor="middle">+</text>')
        parts.append(f'<line x1="{dx-4}" y1="{ym}" x2="{dx}" y2="{ym}" stroke="{c["dark"]}" stroke-width="0.95"/>')
        # Decoder slab
        parts.append(f'<polygon points="{dx},{dy} {dx+dw},{dy} {dx+dw+5},{dy-4} {dx+5},{dy-4}" fill="{c["accent"]}" fill-opacity="0.32" stroke="{c["accent"]}" stroke-width="0.7"/>')
        parts.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.95"/>')
        parts.append(f'<text x="{dx+dw*0.5}" y="{dy+dh*0.70}" font-family="Helvetica, Arial, sans-serif" font-size="6.4" font-weight="700" fill="{c["accent"]}" text-anchor="middle">{plbl}</text>')
        if idx < len(dec) - 1:
            # Top-down upsample arrow from P_{i+1} above down into this (+) fusion node
            above_ym = dec[idx + 1][1] + dec[idx + 1][3] * 0.5
            above_x = dec[idx + 1][0] - 8
            parts.append(f'<path d="M {above_x} {above_ym+4.2} L {dx-8} {ym-4.4}" fill="none" stroke="{c["dark"]}" stroke-width="0.95" stroke-dasharray="2.0,1.2"/>')
            parts.append(f'<polygon points="{dx-10.2},{ym-6.8} {dx-8},{ym-4.0} {dx-5.8},{ym-6.8}" fill="{c["dark"]}"/>')
    return (160.0, 88.0, "".join(parts))


def mod_moe_sparse_router_block(theme: str = "plum", n_experts: int = 4, framed: bool = False) -> tuple[float, float, str]:
    """Authentic Sparse Mixture-of-Experts (MoE) Layer: Input Token Strip -> Top-K Gating Bars -> Sparse Routing Wires -> Expert FFNs -> Σ."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="161" height="87" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Left: Input Token Sequence Strip
    for ti in range(4):
        ty = 16 + ti * 14
        parts.append(f'<rect x="6" y="{ty}" width="16" height="10" rx="1.4" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.85"/>')
        parts.append(f'<text x="14" y="{ty+7.0}" font-family="Helvetica, Arial, sans-serif" font-size="5.6" font-weight="700" fill="{c["dark"]}" text-anchor="middle">t{ti+1}</text>')
    # Router Gate probability distribution box
    parts.append(f'<rect x="32" y="20" width="26" height="48" rx="2.2" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.append(f'<text x="45" y="30" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Top-2</text>')
    for k, bh in enumerate([16, 5, 19, 6]):
        col = c["accent"] if bh > 10 else "#CBD5E1"
        parts.append(f'<rect x="{35+k*5.4}" y="{62-bh}" width="4.0" height="{bh}" rx="0.6" fill="{col}"/>')
    parts.append(f'<line x1="22" y1="44" x2="32" y2="44" stroke="{c["dark"]}" stroke-width="1.1"/>')
    # Sparse routing wires -> Parallel Expert FFN Slabs (2 active highlighted, 2 dormant grey)
    active_set = {0, 2}
    for ei in range(n_experts):
        ey = 10 + ei * 18.5
        act = ei in active_set
        w_col = c["accent"] if act else "#CBD5E1"
        lw = "1.35" if act else "0.65"
        dash = "" if act else ' stroke-dasharray="2.2,1.6"'
        parts.append(f'<path d="M 58 44 C 69 44, 70 {ey+7}, 82 {ey+7}" fill="none" stroke="{w_col}" stroke-width="{lw}"{dash}/>')
        fc = c["accent_light"] if act else "#F8FAFC"
        sc = c["accent"] if act else "#94A3B8"
        tc = c["accent"] if act else "#94A3B8"
        parts.append(f'<rect x="82" y="{ey}" width="40" height="14" rx="2.0" fill="{fc}" stroke="{sc}" stroke-width="{1.05 if act else 0.7}"/>')
        parts.append(f'<text x="102" y="{ey+9.2}" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{tc}" text-anchor="middle">Expert {ei+1}</text>')
        parts.append(f'<path d="M 122 {ey+7} C 132 {ey+7}, 134 44, 144 44" fill="none" stroke="{w_col}" stroke-width="{lw}"{dash}/>')
    # Weighted Combine Σ node
    parts.append(f'<circle cx="151" cy="44" r="7.5" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.1"/>')
    parts.append(f'<text x="151" y="46.8" font-family="Helvetica, Arial, sans-serif" font-size="8.4" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Σ</text>')
    return (164.0, 88.0, "".join(parts))


def mod_pll_serdes_analog_frontend(theme: str = "amber", framed: bool = False) -> tuple[float, float, str]:
    """Authentic High-Speed SerDes / Mixed-Signal Analog Front-End (CTLE -> DFE Summer -> Slicer -> CDR/PLL feedback)."""
    c = _t(theme)
    parts: list[str] = []
    if framed:
        parts.append(f'<rect x="1.5" y="1.5" width="161" height="79" rx="3" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.0"/>')
    # Differential input pair -> CTLE Op-Amp triangle
    parts.append(f'<line x1="6" y1="24" x2="22" y2="24" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<line x1="6" y1="32" x2="22" y2="32" stroke="{c["mid"]}" stroke-width="1.05"/>')
    parts.append(f'<polygon points="22,16 22,40 48,28" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<text x="31" y="30.2" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">CTLE</text>')
    # DFE Summer (+) node
    parts.append(f'<line x1="48" y1="28" x2="62" y2="28" stroke="{c["dark"]}" stroke-width="1.1"/>')
    parts.append(f'<circle cx="68" cy="28" r="6.2" fill="#FFFFFF" stroke="{c["dark"]}" stroke-width="1.05"/>')
    parts.append(f'<text x="68" y="30.5" font-family="Helvetica, Arial, sans-serif" font-size="8.0" font-weight="700" fill="{c["dark"]}" text-anchor="middle">+</text>')
    # Slicer / Comparator latch + Eye-diagram motif
    parts.append(f'<line x1="74.2" y1="28" x2="88" y2="28" stroke="{c["dark"]}" stroke-width="1.1"/>')
    parts.append(f'<rect x="88" y="18" width="28" height="20" rx="2.0" fill="{c["pale"]}" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.append(f'<text x="102" y="30.2" font-family="Helvetica, Arial, sans-serif" font-size="6.2" font-weight="700" fill="{c["dark"]}" text-anchor="middle">Slicer</text>')
    # Output PAM4 / NRZ Deserializer
    parts.append(f'<line x1="116" y1="28" x2="128" y2="28" stroke="{c["dark"]}" stroke-width="1.1"/>')
    parts.append(f'<rect x="128" y="18" width="28" height="20" rx="2.0" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="1.0"/>')
    parts.append(f'<text x="142" y="30.2" font-family="Helvetica, Arial, sans-serif" font-size="6.0" font-weight="700" fill="{c["accent"]}" text-anchor="middle">DeMux</text>')
    # Bottom DFE Tap & CDR/PLL feedback loop
    parts.append(f'<rect x="54" y="54" width="36" height="15" rx="2.0" fill="{c["light"]}" stroke="{c["dark"]}" stroke-width="0.95"/>')
    parts.append(f'<text x="72" y="63.8" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["dark"]}" text-anchor="middle">DFE Taps</text>')
    parts.append(f'<rect x="102" y="54" width="38" height="15" rx="2.0" fill="{c["accent_light"]}" stroke="{c["accent"]}" stroke-width="0.95"/>')
    parts.append(f'<text x="121" y="63.8" font-family="Helvetica, Arial, sans-serif" font-size="5.8" font-weight="700" fill="{c["accent"]}" text-anchor="middle">CDR / PLL</text>')
    # Feedback routing wires
    parts.append(f'<path d="M 122 28 L 122 54" fill="none" stroke="{c["accent"]}" stroke-width="0.95"/>')
    parts.append(f'<path d="M 102 61.5 L 90 61.5" fill="none" stroke="{c["dark"]}" stroke-width="0.95"/>')
    parts.append(f'<path d="M 68 54 L 68 34.5" fill="none" stroke="{c["dark"]}" stroke-width="1.0"/>')
    parts.append(f'<path d="M 102 54 L 102 38.5" fill="none" stroke="{c["accent"]}" stroke-width="0.95" stroke-dasharray="2.2,1.2"/>')
    return (164.0, 78.0, "".join(parts))















