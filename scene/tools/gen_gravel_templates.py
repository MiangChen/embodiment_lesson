#!/usr/bin/env python3
"""Generate deterministic angular rock templates for the standalone gravel pit.

Each template is a low-poly convex hull of irregular points sampled around a
flattened ellipsoid.  The templates are stored as plain JSON so the Blender
builder does not need SciPy at build time.

Run with a Python that provides scipy + numpy:
  PYTHONPATH=/tmp/scipy-lib python3 tools/gen_gravel_templates.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "materials" / "gravel" / "stone_templates.json"


def make_template(rng, points, zscale, xy_aniso):
    # Points on a rough ellipsoid, deliberately uneven so the hull is angular.
    dirs = rng.standard_normal((points, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    radii = rng.uniform(0.72, 1.06, points)
    p = dirs * radii[:, None]
    p[:, 0] *= xy_aniso[0]
    p[:, 1] *= xy_aniso[1]
    p[:, 2] *= zscale
    # Small random shear keeps faces from looking like a regular polyhedron.
    p += rng.normal(0.0, 0.035, (points, 3))
    hull = ConvexHull(p)
    p = p / np.max(np.linalg.norm(p, axis=1))
    faces = []
    for simplex, eq in zip(hull.simplices, hull.equations):
        a, b, c = map(int, simplex)
        n = np.cross(p[b] - p[a], p[c] - p[a])
        if np.dot(n, eq[:3]) < 0:
            b, c = c, b
        faces.append([a, b, c])
    return {"vertices": np.round(p, 6).tolist(), "faces": faces}


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026122407)
    groups = {
        # Crushed angular chunks: mostly blocky, some flatter fragments.
        "chunks": [
            make_template(rng, int(rng.integers(11, 17)), float(rng.uniform(0.50, 0.82)),
                          (float(rng.uniform(0.78, 1.08)), float(rng.uniform(0.72, 1.05))))
            for _ in range(56)
        ],
        # Larger tabular slabs like the dry angular reference scan.
        "slabs": [
            make_template(rng, int(rng.integers(10, 15)), float(rng.uniform(0.23, 0.43)),
                          (float(rng.uniform(0.78, 1.12)), float(rng.uniform(0.62, 1.02))))
            for _ in range(32)
        ],
        # Very small grit: fewer points, fewer facets, still irregular.
        "grit": [
            make_template(rng, int(rng.integers(6, 10)), float(rng.uniform(0.48, 0.84)),
                          (float(rng.uniform(0.78, 1.10)), float(rng.uniform(0.72, 1.06))))
            for _ in range(32)
        ],
    }
    doc = {"seed": 2026122407, "normalization": "max vertex norm = 1", "groups": groups}
    OUT.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    for name, items in groups.items():
        print(name, len(items), "templates; verts", min(len(t["vertices"]) for t in items), "-", max(len(t["vertices"]) for t in items), "; faces", min(len(t["faces"]) for t in items), "-", max(len(t["faces"]) for t in items), "; avg faces", round(float(np.mean([len(t["faces"]) for t in items])), 2))
    print(OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
