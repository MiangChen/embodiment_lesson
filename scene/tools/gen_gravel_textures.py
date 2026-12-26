#!/usr/bin/env python3
"""Generate the seamless dusty fine-gravel matrix maps for the gravel pit.

The visible fill is real faceted stone geometry; these maps texture the compacted
fine gravel / dust bed that shows between and beneath the stones.  Seamless
periodic noise is shared with the v0.5 texture generator (numpy + Pillow only).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from gen_v05_textures import noise, save_rgb, normal_from_height

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "materials" / "gravel"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=1024)
    args = ap.parse_args()
    n = args.size
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026122408)
    tile_m = 0.42
    px_m = tile_m / n
    fine = noise((n, n), 0.62, rng)
    med = noise((n, n), 1.65, rng)
    coarse = noise((n, n), 5.0, rng)
    cloud = noise((n, n), 42.0, rng)
    grain = 0.52 * fine + 0.34 * med + 0.22 * coarse
    # Dry warm tan-brown compacted fines, deliberately darker than the stones.
    light = np.array([0.605, 0.475, 0.365])
    dark = np.array([0.405, 0.300, 0.228])
    mix = np.clip(0.50 + 0.24 * cloud + 0.13 * coarse + 0.07 * med, 0.0, 1.0)[..., None]
    rgb = dark[None, None, :] * (1 - mix) + light[None, None, :] * mix
    rgb += (0.050 * grain + 0.017 * cloud)[..., None]
    # Sparse dark mineral grains and pale silt / quartz flecks.
    dark_fleck = np.clip((fine - 1.18) * 0.65, 0.0, 0.48)
    light_fleck = np.clip((-fine - 1.12) * 0.55, 0.0, 0.42)
    rgb = rgb * (1 - 0.55 * dark_fleck[..., None]) + np.array([0.225, 0.185, 0.150])[None, None, :] * (0.55 * dark_fleck[..., None])
    rgb = rgb * (1 - 0.42 * light_fleck[..., None]) + np.array([0.78, 0.67, 0.54])[None, None, :] * (0.42 * light_fleck[..., None])
    save_rgb(OUT / "gravel_matrix_basecolor.jpg", rgb)
    height = 0.00052 * fine + 0.00036 * med + 0.00016 * coarse
    normal = normal_from_height(height, px_m, 1.0)
    save_rgb(OUT / "gravel_matrix_normal.png", normal)
    print("gravel matrix", tile_m, "m repeat", n, "px; normal std", float(normal.std()))
    for p in sorted(OUT.glob("gravel_matrix_*")):
        print(f"  {p.name}: {p.stat().st_size / 1024:.1f} KiB")


if __name__ == "__main__":
    main()
