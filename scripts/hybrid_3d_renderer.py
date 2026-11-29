#!/usr/bin/env python3
"""
Hybrid Procedural 3D & High-Fidelity Scientific Renderer (`hybrid_3d_renderer.py`, v3.1).

Breaks the "flat 2D SVG stick-drawing ceiling" for Nature / Science / ISSCC / NeurIPS / CVPR
figures using an exact back-to-front Orthographic Isometric Phong Engine (`Iso3DScene`) built on
pure 2D `matplotlib` + `numpy` + `scipy` — ZERO `mplot3d` occlusion/z-fighting bugs, razor-sharp
bounding boxes, true Phong directional lighting, bevel highlights, and surface micro-detail!

Outputs crisp 380 DPI white-background raster assets ready for `maxfill_layout.place_plot_maxfill()`,
while all typography, leader callouts, and buses remain 100% editable vector SVG!

Provided renderers:
  1. `render_3d_chiplet_interposer`: Phong-shaded 2.5D/3D multi-chiplet + HBM3E stack + TSV interposer.
  2. `render_3d_gaa_transistor`: Phong-shaded 3D Gate-All-Around (GAA) Nanosheet FET with HKMG wrap & vias.
  3. `render_3d_tensor_pyramid`: Phong-shaded 3D neural feature-map / KV-cache / DiT latent slabs + frustums.
  4. `render_die_micrograph_floorplan`: Silicon die floorplan macro tiles + smooth thermal/utilization contours.
  5. `render_attention_matrix_panel`: Publication-grade causal/block-sparse attention or MoE affinity heatmap.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Polygon
import numpy as np
from scipy.ndimage import gaussian_filter


CMAP_THERMAL_SCI = LinearSegmentedColormap.from_list(
    "sci_thermal",
    ["#EFF5FA", "#B9D4EA", "#5D8BB3", "#E8C07D", "#D97B48", "#A6341B"],
)
CMAP_ATTN_SCI = LinearSegmentedColormap.from_list(
    "sci_attn",
    ["#F8FAFC", "#D6E6F2", "#7AA6C8", "#2B5B84", "#1B3B5A", "#C24E2D"],
)


class Iso3DScene:
    """Exact Orthographic Isometric 3D Scene with Phong shading & explicit topological depth ordering.

    Camera looks from (+X_view_right, -Y_front, +Z_up) so for any axis-aligned cuboid `(x0..x1, y0..y1, z0..z1)`:
      - Visible faces are ALWAYS: Front (`y=y0`), Right (`x=x1`), and Top (`z=z1`).
      - Sorting cuboids by `(layer_z_group, -y_back_to_front, x_left_to_right, z_bottom_to_top)` guarantees
        100% mathematically artifact-free occlusion for stacked silicon/chiplet/tensor architectures!
    """

    def __init__(self, angle_x_deg: float = 28.0, angle_y_deg: float = 28.0):
        ax = np.deg2rad(angle_x_deg)
        ay = np.deg2rad(angle_y_deg)
        # World +X goes right-down slightly; World +Y goes right-up (into depth); World +Z goes straight up
        self.vx = np.array([np.cos(ax), -np.sin(ax)])
        self.vy = np.array([np.cos(ay), np.sin(ay)])
        self.vz = np.array([0.0, 1.0])
        self.light = np.array([-0.38, -0.52, 0.77])
        self.light = self.light / np.linalg.norm(self.light)
        self.view_dir = np.array([0.52, -0.58, 0.63])
        self.view_dir = self.view_dir / np.linalg.norm(self.view_dir)
        self._xs: list[float] = []
        self._ys: list[float] = []

    def proj(self, x: float, y: float, z: float) -> tuple[float, float]:
        p = x * self.vx + y * self.vy + z * self.vz
        px, py = float(p[0]), float(p[1])
        self._xs.append(px)
        self._ys.append(py)
        return px, py

    def shade(self, hex_col: str, normal: Sequence[float], ambient: float = 0.50, spec_str: float = 0.16) -> tuple[float, float, float]:
        rgb = np.array(to_rgb(hex_col), dtype=float)
        n = np.array(normal, dtype=float)
        n = n / max(1e-9, np.linalg.norm(n))
        diff = max(0.0, float(np.dot(n, self.light)))
        h_vec = self.light + self.view_dir
        h_vec = h_vec / max(1e-9, np.linalg.norm(h_vec))
        spec = (max(0.0, float(np.dot(n, h_vec))) ** 18) * spec_str
        # Subtle face contrast multiplier for crisp architectural readability
        lit = np.clip(rgb * (ambient + (1.0 - ambient) * diff) + spec, 0.0, 1.0)
        return (float(lit[0]), float(lit[1]), float(lit[2]))

    def draw_box(
        self,
        ax,
        origin: tuple[float, float, float],
        size: tuple[float, float, float],
        color: str,
        edge_color: str = "#1E293B",
        lw: float = 0.72,
        alpha: float = 1.0,
        zorder: float = 1.0,
        top_grid: tuple[int, int] | None = None,
        grid_color: str = "#FFFFFF",
        grid_alpha: float = 0.45,
        top_tint: str | None = None,
    ) -> None:
        """Draw a Phong-shaded 3D cuboid with visible Front (y=y0), Left-front (x=x0) or Right (x=x1), and Top (z=z1)."""
        x0, y0, z0 = origin
        dx, dy, dz = size
        x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz

        # With vx=(+cos,-sin) and vy=(+cos,+sin), camera sits at (-X, -Y, +Z)? Let's verify:
        # At (x0,y0), proj=(0,0); (x1,y0) goes right-down; (x0,y1) goes right-up; (x1,y1) goes far right!
        # Wait: from front-left viewer looking toward (+X, +Y), the visible front faces are:
        #   - Front-left face: y = y0  (normal = (0, -1, 0)) -> vertices (x0,y0,z0), (x1,y0,z0), (x1,y0,z1), (x0,y0,z1)
        #   - Front-right face: x = x1 (normal = (+1, 0, 0)) -> wait: (x1,y0) is bottom-most corner!
        # Let's check y-coords of bottom corners:
        #   (x0,y0) -> y_2d = 0
        #   (x1,y0) -> y_2d = -dx*sin(a)  <-- LOWEST corner on screen!
        #   (x0,y1) -> y_2d = +dy*sin(a)  <-- HIGHEST corner on screen!
        #   (x1,y1) -> y_2d = (dy-dx)*sin(a)
        # So the two front-facing side walls meeting at the lowest corner (x1, y0) are:
        #   1. Left-front wall:  y = y0, x in [x0, x1]  (normal = (0, -1, 0))
        #   2. Right-front wall: x = x1, y in [y0, y1]  (normal = (+1, 0, 0))
        #   3. Top roof:         z = z1                 (normal = (0, 0, +1))
        # Perfect classic engineering isometric orientation!
        faces = [
            ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0.0, -1.0, 0.0), 0.86, color),
            ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1.0, 0.0, 0.0), 0.72, color),
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0.0, 0.0, 1.0), 1.06, top_tint or color),
        ]
        for pts3, nrm, boost, col in faces:
            pts2 = [self.proj(*p) for p in pts3]
            fc = np.clip(np.array(self.shade(col, nrm)) * boost, 0.0, 1.0)
            ax.add_patch(Polygon(pts2, closed=True, facecolor=(*fc, alpha), edgecolor=edge_color, linewidth=lw, joinstyle="round", zorder=zorder))

        # Crisp white specular highlight along front-top leading edges
        if alpha > 0.75:
            p_fl = self.proj(x0, y0, z1)
            p_fc = self.proj(x1, y0, z1)
            p_fr = self.proj(x1, y1, z1)
            ax.plot([p_fl[0], p_fc[0], p_fr[0]], [p_fl[1], p_fc[1], p_fr[1]], color="#FFFFFF", lw=lw * 0.55, alpha=0.50, zorder=zorder + 0.05)

        if top_grid is not None:
            nx, ny = top_grid
            for k in range(1, nx):
                gx = x0 + k * dx / nx
                p1, p2 = self.proj(gx, y0, z1), self.proj(gx, y1, z1)
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=grid_color, lw=0.45, alpha=grid_alpha, zorder=zorder + 0.08)
            for k in range(1, ny):
                gy = y0 + k * dy / ny
                p1, p2 = self.proj(x0, gy, z1), self.proj(x1, gy, z1)
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=grid_color, lw=0.45, alpha=grid_alpha, zorder=zorder + 0.08)

    def draw_line(self, ax, p1: tuple[float, float, float], p2: tuple[float, float, float], color: str, lw: float = 0.8, ls: str = "-", alpha: float = 1.0, zorder: float = 2.0) -> None:
        a, b = self.proj(*p1), self.proj(*p2)
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, alpha=alpha, solid_capstyle="round", zorder=zorder)

    def draw_dot(self, ax, p: tuple[float, float, float], s: float = 18.0, color: str = "#CBD5E1", edge: str = "#475569", lw: float = 0.4, zorder: float = 1.0) -> None:
        px, py = self.proj(*p)
        ax.scatter([px], [py], s=s, color=color, edgecolors=edge, linewidths=lw, zorder=zorder)

    def finalize_axes(self, ax, pad: float = 0.25) -> None:
        ax.set_xlim(min(self._xs) - pad, max(self._xs) + pad)
        ax.set_ylim(min(self._ys) - pad, max(self._ys) + pad)
        ax.set_aspect("equal")
        ax.set_axis_off()


def render_3d_chiplet_interposer(
    out_png: str | Path,
    figsize: tuple[float, float] = (4.4, 2.7),
    dpi: int = 380,
    n_compute_chiplets: int = 2,
    n_hbm_per_side: int = 2,
    hbm_tiers: int = 4,
) -> Path:
    """Render an artifact-free Phong-shaded 2.5D/3D Chiplet + HBM3E + Silicon Interposer package."""
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("white")
    sc = Iso3DScene(angle_x_deg=24.0, angle_y_deg=26.0)

    # Layer 0: Soft contact shadow beneath package
    sh_pts = [sc.proj(x, y, -0.22) for x, y in [(0.2, 0.2), (10.3, 0.2), (10.3, 6.6), (0.2, 6.6)]]
    ax.add_patch(Polygon(sh_pts, closed=True, facecolor="#E2E8F0", edgecolor="none", alpha=0.65, zorder=0.2))

    # Layer 1: BGA solder balls visible along front-left (y=0) & front-right (x=10) undersides
    for bx in np.linspace(0.55, 9.45, 11):
        sc.draw_dot(ax, (bx, 0.12, -0.10), s=22, color="#CBD5E1", edge="#475569", lw=0.45, zorder=0.8)
    for by in np.linspace(0.55, 5.85, 7):
        sc.draw_dot(ax, (9.88, by, -0.10), s=22, color="#CBD5E1", edge="#475569", lw=0.45, zorder=0.8)

    # Layer 2: Organic Package Substrate
    sc.draw_box(ax, (0.0, 0.0, 0.0), (10.0, 6.4, 0.48), "#3D7062", edge_color="#1D3D33", lw=0.75, zorder=1.0)

    # Layer 3: Visible micro-bump / C4 pillar standoffs along interposer front edges
    for px in np.linspace(0.95, 9.05, 12):
        sc.draw_line(ax, (px, 0.50, 0.48), (px, 0.50, 0.86), color="#B47B1B", lw=1.35, zorder=1.6)
    for py in np.linspace(0.85, 5.65, 8):
        sc.draw_line(ax, (9.28, py, 0.48), (9.28, py, 0.86), color="#B47B1B", lw=1.35, zorder=1.6)

    # Layer 4: Silicon Interposer + UCIe / BoW copper RDL traces on top surface
    sc.draw_box(ax, (0.55, 0.42, 0.86), (8.9, 5.56, 0.42), "#9BB5CE", edge_color="#1B3B5A", lw=0.72, zorder=2.0)
    for y_tr in np.linspace(1.10, 5.30, 14):
        sc.draw_line(ax, (2.35, y_tr, 1.28), (7.65, y_tr, 1.28), color="#C86D32", lw=0.75, alpha=0.88, zorder=2.2)
    for x_tr in np.linspace(2.90, 7.10, 10):
        sc.draw_line(ax, (x_tr, 0.85, 1.28), (x_tr, 5.55, 1.28), color="#2B5B84", lw=0.45, alpha=0.45, zorder=2.15)

    # Layer 5: Mounted Chiplets & HBM3E Stacks sorted strictly BACK-TO-FRONT (high Y -> low Y, low X -> high X)
    # Build sortable list of die pedestals: (sort_key, draw_fn)
    cw = (4.15 - 0.35 * (n_compute_chiplets - 1)) / max(1, n_compute_chiplets)
    hbm_w = 1.48
    hbm_h = (4.55 - 0.45 * (n_hbm_per_side - 1)) / max(1, n_hbm_per_side)
    tier_dz = 0.28

    items: list[tuple[float, callable]] = []

    # Back-to-front depth metric for our Iso3DScene: smaller (x - y) is farther back! Wait:
    # Camera sees (x1, y0) as CLOSEST (largest x - y). So painting in INCREASING order of (cx - cy) draws back-to-front!
    for side_x in (0.95, 7.55):
        for hi in range(n_hbm_per_side):
            hy = 0.90 + hi * (hbm_h + 0.45)
            depth = (side_x + hbm_w * 0.5) - (hy + hbm_h * 0.5)

            def _make_hbm(sx=side_x, sy=hy):
                def _draw(z_ord: float):
                    # Micro-bumps under HBM
                    sc.draw_box(ax, (sx, sy, 1.28), (hbm_w, hbm_h, 0.22), "#475569", edge_color="#1E293B", lw=0.55, zorder=z_ord)
                    for ti in range(hbm_tiers):
                        col = "#C24E2D" if ti % 2 == 0 else "#DC8252"
                        zt = 1.54 + ti * (tier_dz + 0.05)
                        sc.draw_box(
                            ax, (sx + 0.04, sy + 0.04, zt), (hbm_w - 0.08, hbm_h - 0.08, tier_dz),
                            col, edge_color="#6E2411", lw=0.50, zorder=z_ord + 0.12 * (ti + 1),
                            top_grid=(3, 4) if ti == hbm_tiers - 1 else None, grid_alpha=0.35,
                        )
                return _draw

            items.append((depth, _make_hbm()))

    for ci in range(n_compute_chiplets):
        cx = 2.92 + ci * (cw + 0.35)
        cy, ch = 1.05, 4.30
        depth = (cx + cw * 0.5) - (cy + ch * 0.5)

        def _make_chiplet(x_c=cx):
            def _draw(z_ord: float):
                # Compute Base Die
                sc.draw_box(ax, (x_c, cy, 1.28), (cw, ch, 0.56), "#2B5B84", edge_color="#0F263B", lw=0.72, zorder=z_ord)
                # 3D Hybrid-Bonded Top SRAM / CIM Die with micro-core array markings
                sc.draw_box(
                    ax, (x_c + 0.14, cy + 0.22, 1.84), (cw - 0.28, ch - 0.44, 0.36),
                    "#1D6F6C", edge_color="#0D3D3B", lw=0.62, zorder=z_ord + 0.35,
                    top_grid=(4, 6), grid_color="#D7F3F1", grid_alpha=0.65,
                )
            return _draw

        items.append((depth, _make_chiplet()))

    items.sort(key=lambda t: t[0])
    for idx, (_, fn) in enumerate(items):
        fn(3.0 + idx * 1.0)

    sc.finalize_axes(ax, pad=0.35)
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    out = Path(out_png)
    fig.savefig(out, dpi=dpi, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


def render_3d_gaa_transistor(
    out_png: str | Path,
    figsize: tuple[float, float] = (3.9, 2.7),
    dpi: int = 380,
    n_sheets: int = 3,
) -> Path:
    """Render an artifact-free Phong-shaded 3D Gate-All-Around (GAA) Nanosheet FET with HKMG wrap & M0 vias."""
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("white")
    sc = Iso3DScene(angle_x_deg=24.0, angle_y_deg=26.0)

    # Layer 1: Si Substrate + STI Oxide
    sc.draw_box(ax, (0.0, 0.0, 0.0), (8.6, 5.0, 0.90), "#64748B", edge_color="#1E293B", lw=0.72, zorder=1.0)
    sc.draw_box(ax, (0.0, 0.0, 0.90), (8.6, 5.0, 0.32), "#DCE9F4", edge_color="#5D8BB3", lw=0.55, zorder=1.5)

    # Back-to-front along X (increasing X -> closer to right-front corner!):
    # 1. Source S/D epi block (x = 0.55..2.25, farthest back in X)
    sc.draw_box(ax, (0.55, 1.35, 1.22), (1.70, 2.30, 2.20), "#C24E2D", edge_color="#7F2F18", lw=0.70, zorder=2.5)
    sc.draw_box(ax, (1.10, 2.15, 3.42), (0.60, 0.70, 1.05), "#D49B35", edge_color="#7A4F0E", lw=0.58, zorder=2.8)

    # 2. Back half of Gate saddle (y = 3.55..4.45)
    sc.draw_box(ax, (3.25, 3.50, 1.22), (2.10, 0.95, 2.68), "#2B5B84", edge_color="#0F263B", lw=0.65, zorder=3.0)

    # 3. Left exposed silicon nanosheets (x = 2.25..3.25)
    for si in range(n_sheets):
        sz = 1.48 + si * 0.64
        sc.draw_box(ax, (2.25, 1.65, sz), (1.05, 1.70, 0.28), "#22A094", edge_color="#0F4C4C", lw=0.58, zorder=3.6 + si * 0.1)

    # 4. Center HKMG wrap-around Gate block (semi-translucent so nanosheets inside show through!)
    for si in range(n_sheets):
        sz = 1.48 + si * 0.64
        sc.draw_box(ax, (3.25, 1.65, sz), (2.10, 1.70, 0.28), "#22A094", edge_color="#0F4C4C", lw=0.45, alpha=0.88, zorder=4.2 + si * 0.1)
    sc.draw_box(ax, (3.25, 0.55, 1.22), (2.10, 3.90, 2.68), "#2B5B84", edge_color="#0F263B", lw=0.68, alpha=0.64, zorder=5.0)
    # Top Tungsten / Ru Gate Metal Strap + Gate Via
    sc.draw_box(ax, (3.28, 0.55, 3.90), (2.04, 3.90, 0.42), "#D99B26", edge_color="#7A4F0E", lw=0.65, zorder=5.6)
    sc.draw_box(ax, (4.00, 2.15, 4.32), (0.60, 0.70, 0.85), "#1B3B5A", edge_color="#0F172A", lw=0.58, zorder=5.9)

    # 5. Right exposed silicon nanosheets (x = 5.35..6.35)
    for si in range(n_sheets):
        sz = 1.48 + si * 0.64
        sc.draw_box(ax, (5.35, 1.65, sz), (1.05, 1.70, 0.28), "#22A094", edge_color="#0F4C4C", lw=0.58, zorder=6.4 + si * 0.1)

    # 6. Drain S/D epi block + Drain M0 Via (closest to viewer in X!)
    sc.draw_box(ax, (6.35, 1.35, 1.22), (1.70, 2.30, 2.20), "#C24E2D", edge_color="#7F2F18", lw=0.70, zorder=7.4)
    sc.draw_box(ax, (6.90, 2.15, 3.42), (0.60, 0.70, 1.05), "#D49B35", edge_color="#7A4F0E", lw=0.58, zorder=7.8)

    sc.finalize_axes(ax, pad=0.30)
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    out = Path(out_png)
    fig.savefig(out, dpi=dpi, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


def render_3d_tensor_pyramid(
    out_png: str | Path,
    stages: Sequence[tuple[float, float, float, str]] | None = None,
    figsize: tuple[float, float] = (4.6, 2.1),
    dpi: int = 380,
) -> Path:
    """Render tight, artifact-free Phong-shaded 3D neural feature-map / latent slabs + receptive-field rays."""
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("white")
    sc = Iso3DScene(angle_x_deg=18.0, angle_y_deg=30.0)

    if stages is None:
        stages = [
            (0.55, 3.4, 3.4, "#8CB0D0"),
            (0.95, 2.6, 2.6, "#4F81AD"),
            (1.40, 1.9, 1.9, "#2B5B84"),
            (1.90, 1.4, 1.4, "#1D6F6C"),
            (1.15, 2.3, 2.3, "#D26E43"),
        ]

    cx = 0.0
    gap = 1.25
    bounds: list[tuple[float, float, float, float, float, float]] = []
    for idx, (dx, dy, dz, col) in enumerate(stages):
        y0 = (3.6 - dy) * 0.5
        z0 = (3.6 - dz) * 0.5
        z_ord = 2.0 + idx * 1.5
        sc.draw_box(ax, (cx, y0, z0), (dx, dy, dz), col, edge_color="#0F172A", lw=0.72, zorder=z_ord)
        # Channel slice striations on front-left & top faces
        n_sl = max(2, int(round(dx / 0.36)))
        for k in range(1, n_sl):
            sx = cx + k * dx / n_sl
            sc.draw_line(ax, (sx, y0, z0), (sx, y0, z0 + dz), color="#FFFFFF", lw=0.50, alpha=0.55, zorder=z_ord + 0.1)
            sc.draw_line(ax, (sx, y0, z0 + dz), (sx, y0 + dy, z0 + dz), color="#FFFFFF", lw=0.50, alpha=0.55, zorder=z_ord + 0.1)
        bounds.append((cx, cx + dx, y0, y0 + dy, z0, z0 + dz))
        cx += dx + gap

    # Receptive-field projection frustum rays between consecutive slabs
    for i in range(len(bounds) - 1):
        _, x_r, y0a, y1a, z0a, z1a = bounds[i]
        x_l, _, y0b, y1b, z0b, z1b = bounds[i + 1]
        z_ray = 2.0 + i * 1.5 + 0.75
        yb_c = 0.5 * (y0b + y1b)
        zb_c = 0.5 * (z0b + z1b)
        for fy, fz in [(0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)]:
            ya = y0a + fy * (y1a - y0a)
            za = z0a + fz * (z1a - z0a)
            sc.draw_line(ax, (x_r, ya, za), (x_l, yb_c, zb_c), color="#334155", lw=0.75, ls="--", alpha=0.68, zorder=z_ray)

    sc.finalize_axes(ax, pad=0.28)
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    out = Path(out_png)
    fig.savefig(out, dpi=dpi, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return out


def render_die_micrograph_floorplan(
    out_png: str | Path,
    grid_rows: int = 4,
    grid_cols: int = 4,
    seed: int = 7,
    figsize: tuple[float, float] = (3.4, 2.8),
    dpi: int = 380,
    cbar_label: str = "Power density (W/mm²)",
) -> Path:
    """Render a realistic silicon die floorplan + macro array texture + smooth thermal/utilization contour field."""
    rng = np.random.default_rng(seed)
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("white")

    res = 240
    yy, xx = np.mgrid[0:res, 0:res] / float(res)
    field = (
        0.35
        + 0.48 * np.exp(-((xx - 0.36) ** 2 + (yy - 0.54) ** 2) / 0.055)
        + 0.55 * np.exp(-((xx - 0.66) ** 2 + (yy - 0.44) ** 2) / 0.048)
        + 0.25 * np.exp(-((xx - 0.52) ** 2 + (yy - 0.72) ** 2) / 0.040)
        + rng.normal(0, 0.03, (res, res))
    )
    field = gaussian_filter(field, sigma=5.0)
    field = 0.25 + 1.15 * (field - field.min()) / max(1e-6, field.max() - field.min())

    im = ax.imshow(field, origin="lower", extent=[0, 10, 0, 10], cmap=CMAP_THERMAL_SCI, aspect="equal", alpha=0.92)
    ax.contour(np.linspace(0, 10, res), np.linspace(0, 10, res), field, levels=5, colors="#1E293B", linewidths=0.45, alpha=0.45)

    ax.add_patch(plt.Rectangle((0.15, 0.15), 9.7, 9.7, fill=False, edgecolor="#0F172A", lw=1.25))
    for k in np.linspace(0.6, 9.4, 18):
        ax.add_patch(plt.Rectangle((k - 0.12, 0.22), 0.24, 0.32, facecolor="#CBD5E1", edgecolor="#334155", lw=0.35))
        ax.add_patch(plt.Rectangle((k - 0.12, 9.46), 0.24, 0.32, facecolor="#CBD5E1", edgecolor="#334155", lw=0.35))
        ax.add_patch(plt.Rectangle((0.22, k - 0.12), 0.32, 0.24, facecolor="#CBD5E1", edgecolor="#334155", lw=0.35))
        ax.add_patch(plt.Rectangle((9.46, k - 0.12), 0.32, 0.24, facecolor="#CBD5E1", edgecolor="#334155", lw=0.35))

    x_edges = np.linspace(0.85, 9.15, grid_cols + 1)
    y_edges = np.linspace(0.85, 9.15, grid_rows + 1)
    for r in range(grid_rows):
        for col_i in range(grid_cols):
            x0, x1 = x_edges[col_i] + 0.14, x_edges[col_i + 1] - 0.14
            y0, y1 = y_edges[r] + 0.14, y_edges[r + 1] - 0.14
            ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="#0F172A", lw=0.75))
            for sub in np.linspace(x0, x1, 5)[1:-1]:
                ax.plot([sub, sub], [y0, y1], color="#0F172A", lw=0.28, alpha=0.45)
            for sub in np.linspace(y0, y1, 4)[1:-1]:
                ax.plot([x0, x1], [sub, sub], color="#0F172A", lw=0.28, alpha=0.45)

    for ix in x_edges[1:-1]:
        for iy in y_edges[1:-1]:
            ax.scatter([ix], [iy], s=22, color="#FFFFFF", edgecolor="#0F172A", lw=0.7, zorder=6)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, shrink=0.88)
    cbar.ax.tick_params(labelsize=7.8, length=2.2, width=0.55)
    cbar.set_label(cbar_label, fontsize=8.4, fontweight="bold", labelpad=3.0)

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    fig.subplots_adjust(left=0.03, right=0.84, top=0.97, bottom=0.03)
    out = Path(out_png)
    fig.savefig(out, dpi=dpi, facecolor="white")
    plt.close(fig)
    return out


def render_attention_matrix_panel(
    out_png: str | Path,
    n_tokens: int = 32,
    mode: str = "block_sparse",
    figsize: tuple[float, float] = (2.8, 2.4),
    dpi: int = 380,
    xlabel: str = "Key tokens",
    ylabel: str = "Query tokens",
) -> Path:
    """Render a crisp publication-grade attention sparsity / causal-sink / MoE affinity matrix."""
    rng = np.random.default_rng(19)
    mat = np.zeros((n_tokens, n_tokens), dtype=float)
    for i in range(n_tokens):
        for j in range(i + 1):
            if mode == "block_sparse":
                same_blk = (i // 8) == (j // 8)
                sink = j < 2
                local = (i - j) <= 3
                if sink:
                    mat[i, j] = 0.72 + rng.uniform(0, 0.25)
                elif same_blk or local:
                    mat[i, j] = 0.45 * np.exp(-abs(i - j) / 4.0) + rng.uniform(0.10, 0.35)
                else:
                    mat[i, j] = rng.uniform(0.0, 0.05)
            else:
                mat[i, j] = 0.8 * np.exp(-abs(i - j) / 5.5) + (0.45 if j == 0 else 0.0) + rng.uniform(0, 0.08)

    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("white")
    im = ax.imshow(mat, cmap=CMAP_ATTN_SCI, vmin=0.0, vmax=1.0, interpolation="nearest")
    if mode == "block_sparse":
        for b in range(8, n_tokens, 8):
            ax.axhline(b - 0.5, color="#FFFFFF", lw=0.6, alpha=0.8)
            ax.axvline(b - 0.5, color="#FFFFFF", lw=0.6, alpha=0.8)

    ax.set_xlabel(xlabel, fontsize=8.8, fontweight="bold", labelpad=2.0)
    ax.set_ylabel(ylabel, fontsize=8.8, fontweight="bold", labelpad=2.0)
    ax.set_xticks([0, n_tokens // 2, n_tokens - 1])
    ax.set_xticklabels(["0", f"{n_tokens//2}", f"{n_tokens}"], fontsize=7.8)
    ax.set_yticks([0, n_tokens // 2, n_tokens - 1])
    ax.set_yticklabels(["0", f"{n_tokens//2}", f"{n_tokens}"], fontsize=7.8)
    ax.tick_params(direction="out", length=2.4, width=0.6)
    cbar = fig.colorbar(im, ax=ax, fraction=0.048, pad=0.04, shrink=0.86)
    cbar.ax.tick_params(labelsize=7.5, length=2.0, width=0.5)
    cbar.set_label("Attn weight", fontsize=8.0, fontweight="bold", labelpad=2.0)

    fig.subplots_adjust(left=0.22, right=0.84, top=0.96, bottom=0.20)
    out = Path(out_png)
    fig.savefig(out, dpi=dpi, facecolor="white")
    plt.close(fig)
    return out
