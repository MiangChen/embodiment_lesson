#!/usr/bin/env python3
"""Generate seamless PBR textures for the robot-debug-center finishes.

Outputs (all embedded into the final GLB by tools/enhance_materials.py):
  materials/porcelain_tile_basecolor.jpg  - sRGB albedo, 2x2 warm ivory-greige porcelain tiles
  materials/porcelain_tile_normal.png     - OpenGL/glTF tangent-space normal, recessed grout + eased tile edges
  materials/porcelain_tile_orm.png        - R = occlusion, G = roughness, B = metallic (0)

Tile module: 1.200 m x 1.200 m, grout joint ~3 mm. One texture repeat covers
2.400 m x 2.400 m (four distinct tiles with individual tone / veining).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

# ----------------------------- parameters ---------------------------------
SIZE = 2048
TILES = 2
TILE_M = 1.20
GROUT_HALF = 0.0015      # half joint width in metres (3 mm joint)
BEVEL_W = 0.0035         # eased tile edge width beyond the joint
GROUT_DEPTH = 0.0020     # recess depth in metres
AA = 0.00045             # edge anti-alias width in metres

# Tile palette in sRGB floats. Warm ivory-greige glazed porcelain with delicate stone-look veining.
DARK_TONE = np.array([0.635, 0.585, 0.520], dtype=np.float64)
LIGHT_TONE = np.array([0.785, 0.735, 0.665], dtype=np.float64)
VEIN_LIGHT = np.array([0.885, 0.845, 0.785], dtype=np.float64)
VEIN_DARK = np.array([0.485, 0.445, 0.395], dtype=np.float64)
SPECK_DARK = np.array([0.410, 0.370, 0.320], dtype=np.float64)
GROUT_BASE = np.array([0.365, 0.340, 0.305], dtype=np.float64)

TILE_TONE = [0.985, 1.025, 1.000, 1.040]   # per-tile fired tone variation
TILE_WARM = [0.000, 0.006, -0.004, 0.003]  # tiny warm/cool batch variation
TILE_ROUGH = [0.000, -0.012, 0.012, -0.006]


def smoothstep(lo: float, hi: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def blur_array(data: np.ndarray, sigma) -> np.ndarray:
    """Periodic Gaussian blur via FFT (no scipy binary dependency)."""
    if isinstance(sigma, (tuple, list)):
        sy, sx = sigma
    else:
        sy = sx = sigma
    fy = np.fft.fftfreq(data.shape[0])[:, None]
    fx = np.fft.rfftfreq(data.shape[1])[None, :]
    filt = np.exp(-2.0 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))
    return np.fft.irfft2(np.fft.rfft2(data) * filt, s=data.shape)


def fft_noise(shape, sigma, rng: np.random.Generator) -> np.ndarray:
    """Periodic Gaussian-filtered white noise, zero mean / unit std."""
    white = rng.standard_normal(shape).astype(np.float64)
    out = blur_array(white, sigma)
    out -= out.mean()
    out /= out.std() + 1e-12
    return out


def make_tile(n: int, rng: np.random.Generator, index: int):
    """Return (rgb, roughness, micro_height_m) for one 1.2 m tile."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float64) / n

    # Natural cloud / mineral movement: broad drift + mid clouds + fine grain.
    low = fft_noise((n, n), 120, rng)
    low2 = fft_noise((n, n), 62, rng)
    mid = fft_noise((n, n), 24, rng)
    fine = fft_noise((n, n), 7.0, rng)
    micro = fft_noise((n, n), 1.4, rng)
    composition = 0.30 * low + 0.24 * low2 + 0.22 * mid + 0.16 * fine
    c = 0.5 + 0.5 * np.tanh(0.60 * composition)

    # Soft directional mineral clouds (anisotropic) for a limestone-like flow.
    flow = fft_noise((n, n), (11.0, 70.0), rng)
    c = np.clip(c + 0.022 * flow, 0.0, 1.0)

    rgb = DARK_TONE[None, None, :] + (LIGHT_TONE - DARK_TONE)[None, None, :] * c[..., None]

    # --- Delicate calcite veins -------------------------------------------------
    # Each family is a warped sine; envelope makes veins fade in and out.
    light_vein_total = np.zeros((n, n), dtype=np.float64)
    dark_vein_total = np.zeros((n, n), dtype=np.float64)
    for k in range(2):
        angle = rng.uniform(-0.62, 0.62) + (0.0 if k == 0 else rng.uniform(0.9, 1.4))
        freq = rng.uniform(1.15, 1.9) if k == 0 else rng.uniform(1.7, 2.5)
        warp_big = fft_noise((n, n), 58, rng)
        warp_small = fft_noise((n, n), 17, rng)
        phase = (2.0 * np.pi * freq * (xx * np.cos(angle) + yy * np.sin(angle))
                 + 1.25 * warp_big + 0.38 * warp_small + rng.uniform(0, 2 * np.pi))
        s = np.sin(phase)
        width = rng.uniform(0.040, 0.072) if k == 0 else rng.uniform(0.032, 0.055)
        core = np.exp(-(s / width) ** 2)
        envelope_n = fft_noise((n, n), 55, rng)
        envelope = smoothstep(-0.85, 0.75, envelope_n)
        strength = rng.uniform(0.44, 0.62) if k == 0 else rng.uniform(0.26, 0.42)
        light_vein_total += core * envelope * strength

    # One narrower, darker mineral hairline family, intentionally sparse.
    angle = rng.uniform(-0.5, 0.5) + rng.uniform(0.7, 1.3)
    freq = rng.uniform(1.6, 2.4)
    warp = 1.35 * fft_noise((n, n), 46, rng) + 0.34 * fft_noise((n, n), 13, rng)
    phase = 2.0 * np.pi * freq * (xx * np.cos(angle) + yy * np.sin(angle)) + warp + rng.uniform(0, 2 * np.pi)
    core = np.exp(-(np.sin(phase) / rng.uniform(0.020, 0.034)) ** 2)
    envelope = smoothstep(-0.2, 0.95, fft_noise((n, n), 60, rng))
    dark_vein_total = core * envelope * rng.uniform(0.16, 0.26)

    # Subtle halo around the light veins (mineral bloom).
    bloom = blur_array(light_vein_total, 5.0)
    rgb += (VEIN_LIGHT - rgb) * np.clip(0.85 * light_vein_total + 0.16 * bloom, 0.0, 0.95)[..., None]
    rgb += (VEIN_DARK - rgb) * np.clip(dark_vein_total, 0.0, 0.45)[..., None]

    # Fine mineral specks (sparse, tiny, slightly soft).
    speck_raw = rng.standard_normal((n, n))
    speck_dark = np.clip((blur_array(speck_raw, 0.75) - 0.070) * 3.0, 0.0, 1.0)
    speck_light = np.clip((-blur_array(rng.standard_normal((n, n)), 0.9) - 0.078) * 3.0, 0.0, 1.0)
    rgb += (SPECK_DARK - rgb) * (speck_dark * 0.35)[..., None]
    rgb += (VEIN_LIGHT - rgb) * (speck_light * 0.22)[..., None]

    # Per-tile fired tone / batch variation.
    rgb = rgb * TILE_TONE[index]
    rgb[..., 0] += TILE_WARM[index]
    rgb[..., 2] -= TILE_WARM[index] * 0.55
    # Very fine glaze color grain.
    rgb += 0.006 * micro[..., None]
    rgb = np.clip(rgb, 0.0, 1.0)

    # Glazed porcelain roughness: satin-honed glaze, subtle smear variation.
    rough = 0.205 + 0.085 * c + 0.018 * fine + 0.010 * micro + TILE_ROUGH[index]
    rough += 0.030 * np.clip(light_vein_total, 0.0, 1.0)  # calcite slightly more matte
    rough = np.clip(rough, 0.17, 0.38)

    # Micro height: very gentle fired undulation + sub-0.1 mm tile lippage.
    micro_h = 0.000040 * low2 + 0.000016 * mid + 0.000007 * fine
    tile_offset = rng.normal(0.0, 0.00006)
    return rgb, rough, micro_h + tile_offset


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=SIZE)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "materials"))
    args = ap.parse_args()

    n = args.size // TILES
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    # Assemble four distinct tiles.
    rgb_full = np.zeros((args.size, args.size, 3), dtype=np.float64)
    rough_full = np.zeros((args.size, args.size), dtype=np.float64)
    micro_full = np.zeros((args.size, args.size), dtype=np.float64)
    for row in range(TILES):
        for col in range(TILES):
            idx = row * TILES + col
            rng = np.random.default_rng(20261223 + 101 * idx)
            rgb, rough, micro_h = make_tile(n, rng, idx)
            sl = (slice(row * n, (row + 1) * n), slice(col * n, (col + 1) * n))
            rgb_full[sl] = rgb
            rough_full[sl] = rough
            micro_full[sl] = micro_h
            print(f"tile {idx + 1}/{TILES * TILES}: roughness {rough.mean():.3f}, rgb mean {rgb.mean(axis=(0, 1)).round(3)}")

    pattern_m = TILE_M * TILES
    px_m = pattern_m / args.size
    coords = (np.arange(args.size) + 0.5) * px_m
    xm = coords[None, :] % TILE_M
    ym = coords[:, None] % TILE_M
    d_edge = np.minimum(np.minimum(xm, TILE_M - xm), np.minimum(ym, TILE_M - ym))

    # Joint mask: 1 = grout, 0 = tile face.
    g = 1.0 - smoothstep(GROUT_HALF - AA, GROUT_HALF + AA, d_edge)
    g = np.clip(g, 0.0, 1.0)

    # Grout: matte, slightly varied sanded cementitious grout.
    rng_g = np.random.default_rng(777)
    grout_grain = fft_noise((args.size, args.size), 1.6, rng_g)
    grout_cloud = fft_noise((args.size, args.size), 34, rng_g)
    grout_rgb = GROUT_BASE[None, None, :] * (1.0 + 0.045 * grout_cloud[..., None] + 0.035 * grout_grain[..., None])
    grout_rgb = np.clip(grout_rgb, 0.0, 1.0)

    # Slight dirt / shadow at the tile arris just next to the joint.
    edge_dirt = 1.0 - smoothstep(GROUT_HALF, GROUT_HALF + 0.0022, d_edge)
    tile_rgb_edge = rgb_full * (1.0 - 0.070 * edge_dirt[..., None])

    rgb = tile_rgb_edge * (1.0 - g[..., None]) + grout_rgb * g[..., None]
    base_u8 = np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(base_u8, "RGB").save(outdir / "porcelain_tile_basecolor.jpg", quality=94, subsampling=0, optimize=True)

    # Height: recessed flat joint + smooth eased edge + micro-undulation.
    t = np.clip((d_edge - GROUT_HALF) / BEVEL_W, 0.0, 1.0)
    bevel = t * t * (3.0 - 2.0 * t)
    height = -GROUT_DEPTH * (1.0 - bevel) + micro_full * bevel

    # Tangent-space normal (OpenGL / glTF: R=-dH/du, G=+dH/dv_down, B=+1).
    dh_du = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) / (2.0 * px_m)
    dh_dv = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) / (2.0 * px_m)
    nx = -dh_du
    ny = dh_dv
    nz = np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([nx * inv, ny * inv, nz * inv], axis=-1)
    normal_u8 = np.clip(np.round((normal * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(normal_u8, "RGB").save(outdir / "porcelain_tile_normal.png", optimize=True)

    # ORM: R occlusion, G roughness, B metallic.
    grout_rough = np.clip(0.86 + 0.035 * grout_cloud + 0.025 * grout_grain, 0.75, 0.95)
    rough = rough_full * (1.0 - g) + grout_rough * g
    ao = (1.0 - g) * (1.0 - 0.085 * (1.0 - bevel)) + g * 0.52
    metallic = np.zeros_like(rough)
    orm = np.stack([np.clip(ao, 0, 1), np.clip(rough, 0, 1), metallic], axis=-1)
    orm_u8 = np.clip(np.round(orm * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(orm_u8, "RGB").save(outdir / "porcelain_tile_orm.png", optimize=True)

    print(f"pattern repeat {pattern_m:.2f} m | tile {TILE_M:.2f} m | {args.size}px | {px_m * 1000:.3f} mm/px")
    for name in ("porcelain_tile_basecolor.jpg", "porcelain_tile_normal.png", "porcelain_tile_orm.png"):
        p = outdir / name
        print(f"  {name}: {p.stat().st_size / 1024:.1f} KiB")


if __name__ == "__main__":
    main()
