#!/usr/bin/env python3
"""Generate seamless PBR maps for the v0.5 training props.

Outputs (under materials/v05/):
  sand_basecolor.jpg      warm fine quartz sand, sRGB
  sand_normal.png         tangent-space micro-relief (OpenGL / glTF convention)
  concrete_basecolor.jpg  pale cast-concrete / weathered stone curb sides
  concrete_normal.png
  concrete_slate_basecolor.jpg  darker weathered coping on top of the curb
  painted_steel_basecolor.jpg  desaturated blue-grey industrial enamel, RAL-like

No scipy dependency: periodic Gaussian blur is done with FFT so all maps tile cleanly.
Run with the project Python (numpy + Pillow).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def blur(data, sigma):
    if isinstance(sigma, (tuple, list)):
        sy, sx = sigma
    else:
        sy = sx = sigma
    fy = np.fft.fftfreq(data.shape[0])[:, None]
    fx = np.fft.rfftfreq(data.shape[1])[None, :]
    filt = np.exp(-2.0 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))
    return np.fft.irfft2(np.fft.rfft2(data) * filt, s=data.shape)


def noise(shape, sigma, rng):
    w = rng.standard_normal(shape).astype(np.float64)
    o = blur(w, sigma)
    o -= o.mean()
    o /= o.std() + 1e-12
    return o


def save_rgb(path, rgb, quality=None):
    a = np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)
    im = Image.fromarray(a, "RGB")
    if path.suffix.lower() in (".jpg", ".jpeg"):
        im.save(path, quality=quality or 93, subsampling=0, optimize=True)
    else:
        im.save(path, optimize=True)


def normal_from_height(height, px_m, strength=1.0):
    dhdu = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) / (2.0 * px_m)
    dhdv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) / (2.0 * px_m)
    nx = -dhdu * strength
    ny = dhdv * strength
    nz = np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx * inv, ny * inv, nz * inv], axis=-1)
    return n * 0.5 + 0.5


def make_sand(n, rng, outdir):
    tile_m = 0.52
    px_m = tile_m / n
    fine = noise((n, n), 0.75, rng)
    med = noise((n, n), 2.2, rng)
    coarse = noise((n, n), 9.0, rng)
    cloud = noise((n, n), 48.0, rng)
    grain = 0.58 * fine + 0.34 * med + 0.18 * coarse
    # Occasional dark mineral grains and bright quartz flecks.
    dark_grain = np.clip((fine - 0.95) * 0.9, 0.0, 1.0)
    light_grain = np.clip((-fine - 1.05) * 0.7, 0.0, 1.0)
    base = np.array([0.790, 0.705, 0.575])
    warm = np.array([0.705, 0.600, 0.470])
    mix = np.clip(0.50 + 0.25 * cloud + 0.10 * coarse, 0.0, 1.0)[..., None]
    rgb = warm[None, None, :] * (1 - mix) + base[None, None, :] * mix
    rgb += (0.044 * grain + 0.017 * cloud)[..., None]
    rgb = rgb * (1.0 - 0.28 * dark_grain[..., None]) + np.array([0.87, 0.81, 0.68])[None, None, :] * (0.24 * light_grain[..., None])
    # tiny glints from quartz grains, kept sparse
    glint = np.clip((fine - 1.75) * 0.35, 0.0, 0.18)
    rgb += glint[..., None] * np.array([1.0, 0.93, 0.78])[None, None, :]
    save_rgb(outdir / "sand_basecolor.jpg", rgb)
    # Stronger micro-relief so individual quartz grains catch the raking sun.
    height = 0.00048 * fine + 0.00050 * med + 0.00022 * coarse
    normal = normal_from_height(height, px_m, 1.0)
    save_rgb(outdir / "sand_normal.png", normal)
    print("sand", tile_m, "m repeat", n, "px", "height std mm", height.std() * 1000)


def concrete_fields(n, rng):
    low = noise((n, n), 90.0, rng)
    mid = noise((n, n), 28.0, rng)
    fine = noise((n, n), 6.0, rng)
    micro = noise((n, n), 1.15, rng)
    # Small pores / pinholes typical of cast concrete.
    pores_raw = noise((n, n), 1.8, rng)
    pores = np.clip((pores_raw - 2.25) * 1.8, 0.0, 1.0)
    return low, mid, fine, micro, pores


def make_concrete(n, rng, outdir):
    tile_m = 0.80
    px_m = tile_m / n
    low, mid, fine, micro, pores = concrete_fields(n, rng)
    mix = np.clip(0.5 + 0.23 * low + 0.12 * mid + 0.07 * fine, 0.0, 1.0)[..., None]
    light = np.array([0.650, 0.635, 0.600])
    dark = np.array([0.495, 0.485, 0.455])
    rgb = dark[None, None, :] * (1 - mix) + light[None, None, :] * mix
    rgb += (0.018 * fine + 0.012 * micro)[..., None]
    rgb = rgb * (1.0 - 0.38 * pores[..., None])
    # Very restrained warm mineral staining.
    stain = np.clip(noise((n, n), 36.0, rng), 0.0, 2.0)
    rgb += 0.018 * stain[..., None] * np.array([1.0, 0.72, 0.42])[None, None, :]
    save_rgb(outdir / "concrete_basecolor.jpg", rgb)
    height = 0.00028 * fine + 0.00020 * micro - 0.0011 * pores
    save_rgb(outdir / "concrete_normal.png", normal_from_height(height, px_m, 1.0))

    # Darker, rain-marked slate / weathered stone for the top coping ring.
    slate_low, slate_mid, slate_fine, slate_micro, slate_pores = concrete_fields(n, rng)
    smix = np.clip(0.5 + 0.25 * slate_low + 0.13 * slate_mid + 0.06 * slate_fine, 0.0, 1.0)[..., None]
    sl_dark = np.array([0.215, 0.220, 0.225])
    sl_light = np.array([0.405, 0.405, 0.395])
    srgb = sl_dark[None, None, :] * (1 - smix) + sl_light[None, None, :] * smix
    srgb += (0.018 * slate_fine + 0.012 * slate_micro)[..., None]
    # faint lichen / mineral flecks
    lichen = np.clip((slate_mid + 0.35 * slate_fine - 1.45) * 0.25, 0.0, 1.0)
    srgb = srgb * (1 - 0.35 * lichen[..., None]) + np.array([0.60, 0.61, 0.55])[None, None, :] * (0.35 * lichen[..., None])
    srgb = srgb * (1.0 - 0.30 * slate_pores[..., None])
    save_rgb(outdir / "concrete_slate_basecolor.jpg", srgb)
    print("concrete", tile_m, "m repeat", n, "px", "normal std", normal_from_height(height, px_m, 1.0).std())


def make_painted_steel(n, rng, outdir):
    tile_m = 0.40
    px_m = tile_m / n
    low = noise((n, n), 45.0, rng)
    mid = noise((n, n), 11.0, rng)
    fine = noise((n, n), 2.0, rng)
    micro = noise((n, n), 0.8, rng)
    base = np.array([0.305, 0.405, 0.475])
    rgb = base[None, None, :] + (0.019 * low + 0.012 * mid + 0.009 * fine)[..., None]
    # small paint wear chips / darker scuffs
    scuff = np.clip((mid + 0.35 * fine - 1.25) * 0.55, 0.0, 0.45)
    rgb = rgb * (1 - 0.32 * scuff[..., None]) + np.array([0.220, 0.248, 0.272])[None, None, :] * (0.32 * scuff[..., None])
    save_rgb(outdir / "painted_steel_basecolor.jpg", rgb)
    height = 0.00010 * fine + 0.00013 * mid + 0.00007 * micro
    save_rgb(outdir / "painted_steel_normal.png", normal_from_height(height, px_m, 1.0))
    print("painted steel", tile_m, "m repeat", n, "px")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=1024)
    args = ap.parse_args()
    outdir = ROOT / "materials" / "v05"
    outdir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261224)
    make_sand(args.size, rng, outdir)
    make_concrete(args.size, rng, outdir)
    make_painted_steel(min(512, args.size), np.random.default_rng(20261225), outdir)
    for p in sorted(outdir.iterdir()):
        print(f"  {p.name}: {p.stat().st_size / 1024:.1f} KiB")


if __name__ == "__main__":
    main()
