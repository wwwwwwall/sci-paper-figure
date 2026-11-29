#!/usr/bin/env python3
"""
Empirical Anti-AI-Slop Publication Figure Linter.

Audits any generated scientific figure (PNG/JPG/WEBP) against 10 quantitative
visual gates empirically calibrated from our 1,590-figure corpus across Nature,
Nature Electronics/Photonics/Nanotechnology, Microsystems & Nanoengineering,
Science, Science Advances, IEEE TPAMI, ICLR, and IEEE Chip/Instrumentation.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

# Venue target bands derived directly from our N=1,590 real-figure empirical forensics
VENUE_TARGETS: dict[str, dict[str, tuple[float, float]]] = {
    "nature": {
        "aspect_ratio": (0.85, 2.35),
        "near_white_ratio": (0.45, 0.86),
        "neutral_ink_share": (0.40, 0.90),
        "chromatic_area_ratio": (0.015, 0.28),
        "oversat_neon_ratio": (0.0, 0.020),
        "mean_chroma": (18.0, 56.0),
        "hue_perplexity": (1.0, 9.5),
        "hv_alignment_ratio": (0.56, 0.88),
        "quadrant_balance_cv": (0.0, 0.48),
        "edge_density": (0.055, 0.30),
    },
    "science": {
        "aspect_ratio": (0.85, 2.40),
        "near_white_ratio": (0.45, 0.86),
        "neutral_ink_share": (0.38, 0.90),
        "chromatic_area_ratio": (0.015, 0.28),
        "oversat_neon_ratio": (0.0, 0.022),
        "mean_chroma": (18.0, 58.0),
        "hue_perplexity": (1.0, 9.5),
        "hv_alignment_ratio": (0.56, 0.88),
        "quadrant_balance_cv": (0.0, 0.46),
        "edge_density": (0.055, 0.30),
    },
    "tpami": {
        "aspect_ratio": (1.05, 3.10),
        "near_white_ratio": (0.38, 0.84),
        "neutral_ink_share": (0.40, 0.90),
        "chromatic_area_ratio": (0.015, 0.32),
        "oversat_neon_ratio": (0.0, 0.016),
        "mean_chroma": (16.0, 52.0),
        "hue_perplexity": (1.0, 9.0),
        "hv_alignment_ratio": (0.58, 0.90),
        "quadrant_balance_cv": (0.0, 0.44),
        "edge_density": (0.055, 0.32),
    },
    "iclr": {
        "aspect_ratio": (1.05, 3.10),
        "near_white_ratio": (0.44, 0.86),
        "neutral_ink_share": (0.38, 0.90),
        "chromatic_area_ratio": (0.015, 0.28),
        "oversat_neon_ratio": (0.0, 0.016),
        "mean_chroma": (16.0, 54.0),
        "hue_perplexity": (1.0, 9.0),
        "hv_alignment_ratio": (0.58, 0.90),
        "quadrant_balance_cv": (0.0, 0.44),
        "edge_density": (0.055, 0.30),
    },
    "ieee_chip": {
        "aspect_ratio": (0.95, 2.60),
        "near_white_ratio": (0.42, 0.85),
        "neutral_ink_share": (0.44, 0.92),
        "chromatic_area_ratio": (0.012, 0.26),
        "oversat_neon_ratio": (0.0, 0.018),
        "mean_chroma": (16.0, 50.0),
        "hue_perplexity": (1.0, 8.5),
        "hv_alignment_ratio": (0.60, 0.92),
        "quadrant_balance_cv": (0.0, 0.42),
        "edge_density": (0.055, 0.30),
    },
}


def rgb_to_hsv_np(rgb01: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r, g, b = rgb01[..., 0], rgb01[..., 1], rgb01[..., 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    v = maxc
    deltac = maxc - minc
    s = np.where(maxc > 1e-6, deltac / np.maximum(maxc, 1e-6), 0.0)
    h = np.zeros_like(maxc)
    mask = deltac > 1e-6
    rm = mask & (maxc == r)
    gm = mask & (maxc == g)
    bm = mask & (maxc == b)
    h[rm] = (60.0 * ((g[rm] - b[rm]) / deltac[rm])) % 360.0
    h[gm] = (60.0 * ((b[gm] - r[gm]) / deltac[gm]) + 120.0) % 360.0
    h[bm] = (60.0 * ((r[bm] - g[bm]) / deltac[bm]) + 240.0) % 360.0
    return h, s, v


def rgb_to_lab_np(rgb01: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    lin = np.where(rgb01 <= 0.04045, rgb01 / 12.92, ((rgb01 + 0.055) / 1.055) ** 2.4)
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = (0.2126729 * r + 0.7151522 * g + 0.0721750 * b) / 1.00000
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883
    eps, kappa = 0.008856, 903.3
    fx = np.where(x > eps, np.cbrt(np.maximum(x, 0.0)), (kappa * x + 16.0) / 116.0)
    fy = np.where(y > eps, np.cbrt(np.maximum(y, 0.0)), (kappa * y + 16.0) / 116.0)
    fz = np.where(z > eps, np.cbrt(np.maximum(z, 0.0)), (kappa * z + 16.0) / 116.0)
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)


def measure_figure(img_path: Path) -> dict[str, Any]:
    img = Image.open(img_path)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgb = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        rgb = img.convert("RGB")

    w, h = rgb.size
    scale = min(1.0, 560.0 / max(w, h))
    rw, rh = max(32, int(w * scale)), max(32, int(h * scale))
    arr = np.asarray(rgb.resize((rw, rh), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    gray = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

    bw, bh = max(2, int(rw * 0.03)), max(2, int(rh * 0.03))
    border_px = np.concatenate([
        gray[:bh, :].ravel(), gray[-bh:, :].ravel(),
        gray[:, :bw].ravel(), gray[:, -bw:].ravel(),
    ])
    border_lum = float(np.median(border_px))

    H, S, V = rgb_to_hsv_np(arr)
    _, a_ch, b_ch = rgb_to_lab_np(arr)
    chroma = np.sqrt(a_ch ** 2 + b_ch ** 2)

    near_white = (V > 0.93) & (S < 0.07)
    near_white_ratio = float(near_white.mean())
    non_white = ~near_white
    nw_cnt = int(non_white.sum())
    neutral_ink = non_white & ((S < 0.16) | (chroma < 12.0))
    neutral_ink_share = float(neutral_ink.sum() / max(1, nw_cnt))

    chromatic = non_white & (S >= 0.18) & (V >= 0.15) & (chroma >= 14.0)
    chromatic_area_ratio = float(chromatic.mean())
    oversat_neon = (S > 0.85) & (V > 0.80) & (chroma > 65.0)
    oversat_neon_ratio = float(oversat_neon.mean())

    if int(chromatic.sum()) >= 30:
        mean_chroma = float(chroma[chromatic].mean())
        p90_chroma = float(np.percentile(chroma[chromatic], 90))
        hist, _ = np.histogram(H[chromatic], bins=24, range=(0.0, 360.0))
        probs = hist / max(1, hist.sum())
        nz = probs[probs > 0]
        hue_perplexity = float(math.exp(-float((nz * np.log(nz)).sum())))
    else:
        mean_chroma = 0.0
        p90_chroma = 0.0
        hue_perplexity = 0.0

    gx = np.diff(gray, axis=1)[:-1, :]
    gy = np.diff(gray, axis=0)[:, :-1]
    mag = np.sqrt(gx ** 2 + gy ** 2)
    strong = mag > 0.08
    edge_density = float(strong.mean())
    if int(strong.sum()) > 30:
        hv = (np.abs(gx[strong]) > 3.0 * np.abs(gy[strong])) | (np.abs(gy[strong]) > 3.0 * np.abs(gx[strong]))
        hv_alignment_ratio = float(hv.mean())
    else:
        hv_alignment_ratio = 0.0

    mh, mw = rh // 2, rw // 2
    q_dens = [
        float(non_white[:mh, :mw].mean()),
        float(non_white[:mh, mw:].mean()),
        float(non_white[mh:, :mw].mean()),
        float(non_white[mh:, mw:].mean()),
    ]
    quadrant_balance_cv = float(np.std(q_dens) / max(1e-4, float(np.mean(q_dens))))

    return {
        "width": w,
        "height": h,
        "aspect_ratio": round(w / max(1, h), 3),
        "border_lum": round(border_lum, 4),
        "near_white_ratio": round(near_white_ratio, 4),
        "neutral_ink_share": round(neutral_ink_share, 4),
        "chromatic_area_ratio": round(chromatic_area_ratio, 4),
        "oversat_neon_ratio": round(oversat_neon_ratio, 4),
        "mean_chroma": round(mean_chroma, 2),
        "p90_chroma": round(p90_chroma, 2),
        "hue_perplexity": round(hue_perplexity, 2),
        "edge_density": round(edge_density, 4),
        "hv_alignment_ratio": round(hv_alignment_ratio, 4),
        "quadrant_balance_cv": round(quadrant_balance_cv, 4),
    }


def lint_figure(
    img_path: Path,
    venue: str = "nature",
    role: str = "fig1",
    allow_dark: bool = False,
    check_svg_typography: bool = True,
) -> dict[str, Any]:
    img_path = Path(img_path)
    m = measure_figure(img_path)
    bands = dict(VENUE_TARGETS.get(venue.lower(), VENUE_TARGETS["nature"]))
    if role == "fig1":
        # Corpus finding: Fig. 1 has tighter neon ceiling (p90=1.02%), lower chroma,
        # AND must NOT be a hollow timid box-diagram (>78% empty whitespace screams LLM-generated!)
        bands["oversat_neon_ratio"] = (0.0, 0.014)
        bands["mean_chroma"] = (16.0, 50.0)
        bands["near_white_ratio"] = (0.38, 0.78)

    checks: list[dict[str, Any]] = []
    score = 100.0

    def add_check(name: str, status: str, val: Any, target: str, advice: str, penalty: float = 0.0) -> None:
        nonlocal score
        score = max(0.0, score - penalty)
        checks.append({
            "gate": name,
            "status": status,
            "value": val,
            "target": target,
            "advice": advice,
        })

    # 1. Resolution gate (wide panoramic strips may be <420px tall while still crisp at >=1000px wide)
    if m["width"] < 850 or (m["height"] < 300) or (m["width"] * m["height"] < 320_000):
        add_check("resolution", "FAIL", f"{m['width']}x{m['height']}", ">=850px wide & >=300px tall",
                  "Export at >=300-600 DPI matching full journal column width.", 15.0)
    else:
        add_check("resolution", "PASS", f"{m['width']}x{m['height']}", ">=850x300 px", "Crisp print resolution.")

    # 2. Pure white background gate
    if not allow_dark and m["border_lum"] < 0.94:
        add_check("white_canvas_purity", "FAIL", m["border_lum"], ">=0.94 (pure #FFFFFF)",
                  "Remove dark/tinted outer canvas background; 99.7% of top-venue Fig. 1s sit on pure #FFFFFF.", 18.0)
    else:
        add_check("white_canvas_purity", "PASS", m["border_lum"], ">=0.94", "Clean white publication canvas.")

    # 3. Anti-neon / Anti-AI-slop saturation gate
    lo, hi = bands["oversat_neon_ratio"]
    if m["oversat_neon_ratio"] > hi * 1.8:
        add_check("anti_neon_restraint", "FAIL", f"{m['oversat_neon_ratio']*100:.2f}%", f"<={hi*100:.1f}%",
                  "Excessive neon/hyper-saturated pixels detected (classic AI/default-RGB slop). Replace with muted mineral tones.", 18.0)
    elif m["oversat_neon_ratio"] > hi:
        add_check("anti_neon_restraint", "WARN", f"{m['oversat_neon_ratio']*100:.2f}%", f"<={hi*100:.1f}%",
                  "Slightly elevated neon saturation; tone down brightest highlights by 15-25%.", 6.0)
    else:
        add_check("anti_neon_restraint", "PASS", f"{m['oversat_neon_ratio']*100:.2f}%", f"<={hi*100:.1f}%", "Zero neon AI slop.")

    # 4. Mean chroma gate
    lo, hi = bands["mean_chroma"]
    if m["mean_chroma"] > hi + 10:
        add_check("editorial_chroma", "FAIL", m["mean_chroma"], f"{lo:.0f}-{hi:.0f} CIELAB C*",
                  "Color chroma is garishly high compared to top-venue median (~36-38). Desaturate fills and strokes.", 12.0)
    elif m["mean_chroma"] > hi:
        add_check("editorial_chroma", "WARN", m["mean_chroma"], f"{lo:.0f}-{hi:.0f} CIELAB C*",
                  "Chroma slightly hot; consider softer fill tints (6-12% tint) with deeper strokes.", 5.0)
    else:
        add_check("editorial_chroma", "PASS", m["mean_chroma"], f"{lo:.0f}-{hi:.0f} CIELAB C*", "Restrained editorial chroma.")

    # 5. Whitespace breathing room & anti-hollow-box gate
    lo, hi = bands["near_white_ratio"]
    if m["near_white_ratio"] < lo - 0.10:
        add_check("whitespace_budget", "FAIL", f"{m['near_white_ratio']*100:.1f}%", f"{lo*100:.0f}-{hi*100:.0f}%",
                  "Canvas is overcrowded/heavy (corpus median is ~69% white). Open panel gutters and lighten block fills.", 12.0)
    elif role == "fig1" and m["near_white_ratio"] > hi + 0.06:
        add_check("whitespace_budget", "FAIL", f"{m['near_white_ratio']*100:.1f}%", f"{lo*100:.0f}-{hi*100:.0f}%",
                  "Hollow/timid AI box-diagram detected (>84% empty space)! Enlarge graphics & auto-max-fit text inside tight inner boxes.", 14.0)
    elif m["near_white_ratio"] < lo or m["near_white_ratio"] > hi:
        add_check("whitespace_budget", "WARN", f"{m['near_white_ratio']*100:.1f}%", f"{lo*100:.0f}-{hi*100:.0f}%",
                  "Whitespace outside ideal venue band; enlarge graphics/typography to eliminate hollow dead zones inside boxes.", 6.0)
    else:
        add_check("whitespace_budget", "PASS", f"{m['near_white_ratio']*100:.1f}%", f"{lo*100:.0f}-{hi*100:.0f}%", "Publication-grade visual density & breathing room.")

    # 6. Neutral structural ink dominance
    lo, hi = bands["neutral_ink_share"]
    if m["neutral_ink_share"] < lo - 0.12:
        add_check("neutral_structural_ink", "FAIL", f"{m['neutral_ink_share']*100:.1f}%", f">={lo*100:.0f}%",
                  "Too little neutral black/slate structural ink (top journals carry ~64% of ink in charcoal/gray).", 12.0)
    elif m["neutral_ink_share"] < lo:
        add_check("neutral_structural_ink", "WARN", f"{m['neutral_ink_share']*100:.1f}%", f">={lo*100:.0f}%",
                  "Increase neutral slate/charcoal dominance for containers, axes, and reference curves.", 5.0)
    else:
        add_check("neutral_structural_ink", "PASS", f"{m['neutral_ink_share']*100:.1f}%", f">={lo*100:.0f}%", "Strong achromatic structural backbone.")

    # 7. Chromatic area restraint
    lo, hi = bands["chromatic_area_ratio"]
    if m["chromatic_area_ratio"] > hi + 0.10:
        add_check("chromatic_area_budget", "FAIL", f"{m['chromatic_area_ratio']*100:.1f}%", f"<={hi*100:.0f}%",
                  "Color covers too much canvas (corpus median is 9.4%). Reserve color strictly for semantic accents.", 10.0)
    elif m["chromatic_area_ratio"] > hi:
        add_check("chromatic_area_budget", "WARN", f"{m['chromatic_area_ratio']*100:.1f}%", f"<={hi*100:.0f}%",
                  "Reduce solid colored fills to lighter tints so hero signals stand out.", 4.0)
    else:
        add_check("chromatic_area_budget", "PASS", f"{m['chromatic_area_ratio']*100:.1f}%", f"<={hi*100:.0f}%", "Disciplined color coverage.")

    # 8. Hue discipline
    lo, hi = bands["hue_perplexity"]
    if m["hue_perplexity"] > hi + 2.5:
        add_check("hue_discipline", "FAIL", m["hue_perplexity"], f"<={hi:.1f}",
                  "Rainbow palette chaos detected. Restrict figure to 2-4 coherent semantic hue families.", 10.0)
    elif m["hue_perplexity"] > hi:
        add_check("hue_discipline", "WARN", m["hue_perplexity"], f"<={hi:.1f}",
                  "Slightly many hue families; consolidate secondary hues into neutral slate.", 4.0)
    else:
        add_check("hue_discipline", "PASS", m["hue_perplexity"], f"<={hi:.1f}", "Coherent, disciplined hue family.")

    # 9. Orthogonal alignment discipline
    lo, hi = bands["hv_alignment_ratio"]
    if m["hv_alignment_ratio"] < lo - 0.08:
        add_check("orthogonal_alignment", "WARN", f"{m['hv_alignment_ratio']*100:.1f}%", f">={lo*100:.0f}%",
                  "Low horizontal/vertical alignment (corpus median 68%). Snap panels, labels, and routing wires to clean orthogonal grid.", 6.0)
    else:
        add_check("orthogonal_alignment", "PASS", f"{m['hv_alignment_ratio']*100:.1f}%", f">={lo*100:.0f}%", "Crisp orthogonal grid & routing.")

    # 10. Spatial quadrant balance
    lo, hi = bands["quadrant_balance_cv"]
    if m["quadrant_balance_cv"] > hi + 0.14:
        add_check("quadrant_balance", "FAIL", m["quadrant_balance_cv"], f"<={hi:.2f}",
                  "Unbalanced composition with dead corner or heavy lump. Redistribute panels/insets symmetrically.", 10.0)
    elif m["quadrant_balance_cv"] > hi:
        add_check("quadrant_balance", "WARN", m["quadrant_balance_cv"], f"<={hi:.2f}",
                  "Mild spatial imbalance across quadrants; balance panel heights or inset placement.", 4.0)
    else:
        add_check("quadrant_balance", "PASS", m["quadrant_balance_cv"], f"<={hi:.2f}", "Balanced 4-quadrant visual weight.")

    # 11. Zero-Squint Big-Font SVG Typography Gate (auto-runs whenever sibling .svg exists!)
    svg_sibling = img_path.with_suffix(".svg")
    if check_svg_typography and role == "fig1" and svg_sibling.exists():
        import re as _re
        import statistics as _stats
        _txt = svg_sibling.read_text(encoding="utf-8", errors="ignore")
        _pts = [
            float(_m.group(1)) / 0.352777778
            for _m in _re.finditer(r'<text\b[^>]*font-size="([0-9.]+)"', _txt)
            if 0.6 <= float(_m.group(1)) <= 9.0
        ]
        if len(_pts) >= 4:
            _pts.sort()
            _p15 = _pts[max(0, int(len(_pts) * 0.15))]
            _med = _stats.median(_pts)
            m["svg_median_pt"] = round(_med, 2)
            m["svg_p15_pt"] = round(_p15, 2)
            m["svg_min_pt"] = round(_pts[0], 2)
            if _med < 7.0 or _p15 < 6.0:
                add_check(
                    "svg_large_typography", "FAIL",
                    f"median={_med:.1f}pt, p15={_p15:.1f}pt",
                    "median>=8.0pt & p15>=7.0pt",
                    "Ant-sized text detected! Replace hardcoded 5-6pt c.text() with place_text_maxfill() / draw_text_box_maxfill() descending from 14-22pt + Enter line wraps!",
                    14.0,
                )
            elif _med < 8.0 or _p15 < 7.0:
                add_check(
                    "svg_large_typography", "WARN",
                    f"median={_med:.1f}pt, p15={_p15:.1f}pt",
                    "median>=8.0pt & p15>=7.0pt",
                    "Fonts still slightly timid; enlarge text boxes via place_text_maxfill() + Enter line wraps so text fills boundaries cleanly.",
                    6.0,
                )
            else:
                add_check(
                    "svg_large_typography", "PASS",
                    f"median={_med:.1f}pt, p15={_p15:.1f}pt",
                    "median>=8.0pt & p15>=7.0pt",
                    "Bold, zero-squint Max-Fill typography!",
                )

    fails = [c for c in checks if c["status"] == "FAIL"]
    warns = [c for c in checks if c["status"] == "WARN"]
    hard_fail_gates = {"resolution", "white_canvas_purity", "anti_neon_restraint", "editorial_chroma"}
    has_hard_fail = any(c["gate"] in hard_fail_gates for c in fails)
    if has_hard_fail or len(fails) >= 2 or score < 75.0:
        verdict = "FAIL"
    elif fails or len(warns) >= 3:
        verdict = "WARN"
    else:
        verdict = "PASS"
    return {
        "file": str(img_path),
        "venue": venue,
        "role": role,
        "score": round(score, 1),
        "verdict": verdict,
        "fail_count": len(fails),
        "warn_count": len(warns),
        "metrics": m,
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Anti-AI-Slop Publication Figure Linter")
    parser.add_argument("image", type=Path, help="Path to rendered PNG/JPG/WEBP figure")
    parser.add_argument("--venue", default="nature", choices=sorted(VENUE_TARGETS.keys()))
    parser.add_argument("--role", default="fig1", choices=["fig1", "data"])
    parser.add_argument("--allow-dark", action="store_true", help="Allow dark background (e.g. fluorescence/SEM)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    report = lint_figure(args.image, venue=args.venue, role=args.role, allow_dark=args.allow_dark)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"=== Scientific Figure Anti-AI-Slop Audit: {report['verdict']} ({report['score']}/100) ===")
        print(f"File: {report['file']} | Venue: {report['venue']} | Role: {report['role']}")
        for c in report["checks"]:
            tag = {"PASS": "[PASS]", "WARN": "[WARN]", "FAIL": "[FAIL]"}[c["status"]]
            print(f"  {tag} {c['gate']:24s} val={str(c['value']):12s} target={c['target']:22s} -> {c['advice']}")
    sys.exit(0 if report["verdict"] != "FAIL" else 1)


if __name__ == "__main__":
    main()
