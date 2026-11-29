#!/usr/bin/env python3
"""Local CLI bridge to call the persistent NVIDIA A100 Colab GPU Judge (OpenCLIP + DINOv2 + Qwen2.5-VL-7B).
Transfers PNGs via inline base64 over the persistent WebSocket kernel channel (100% immune to Colab HTTP PUT SSL EOFs!).
"""

from __future__ import annotations

import argparse
import base64
import io
import subprocess
import time
from pathlib import Path

from PIL import Image


def run_colab_exec(session: str, code: str, retries: int = 3) -> str:
    last_err = ""
    for attempt in range(retries + 1):
        res = subprocess.run(
            ["colab", "exec", "-s", session],
            input=code,
            text=True,
            capture_output=True,
        )
        if res.returncode == 0:
            return res.stdout
        last_err = f"rc={res.returncode} stdout={res.stdout[-400:]} stderr={res.stderr[-400:]}"
        if attempt < retries:
            time.sleep(2.0)
    raise RuntimeError(f"colab exec failed after {retries+1} attempts: {last_err}")


def encode_image_b64(img_path: Path, max_side: int = 1600) -> str:
    """Lossless/high-quality PNG downscaled only if wider than max_side (keeps crisp detail, fast WS transfer)."""
    img = Image.open(img_path).convert("RGB")
    if max(img.size) > max_side:
        img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--session", default="scifig_gpu")
    p.add_argument("--mode", choices=["blind", "compare", "neural"], required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--venue", default="Nature")
    p.add_argument("--role", default="fig1")
    p.add_argument("--bucket", default="nature_electronics")
    p.add_argument("--title", default="")
    p.add_argument("--out", default="")
    args = p.parse_args()

    img_p = Path(args.image).resolve()
    assert img_p.exists(), f"Missing image: {img_p}"
    remote_p = f"/content/scifig_gpu_work/eval_{img_p.name}"
    b64 = encode_image_b64(img_p, max_side=1600)

    write_preamble = (
        "import base64, json, pathlib\n"
        f"pathlib.Path({remote_p!r}).parent.mkdir(parents=True, exist_ok=True)\n"
        f"pathlib.Path({remote_p!r}).write_bytes(base64.b64decode({b64!r}))\n"
    )
    if args.mode == "neural":
        call = f"print(json.dumps(gpu_score_neural_perceptual({remote_p!r}, bucket={args.bucket!r}), indent=2))"
    elif args.mode == "blind":
        call = (
            f"print(json.dumps(gpu_vlm_audit_blind("
            f"{remote_p!r}, {args.venue!r}, {args.role!r}, {args.title!r}, {args.bucket!r}), indent=2))"
        )
    else:
        call = (
            f"print(json.dumps(gpu_vlm_dissect_comparison("
            f"{remote_p!r}, {args.venue!r}, {args.title!r}), indent=2))"
        )

    out_txt = run_colab_exec(args.session, write_preamble + call).strip()
    print(out_txt)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(out_txt, encoding="utf-8")


if __name__ == "__main__":
    main()
