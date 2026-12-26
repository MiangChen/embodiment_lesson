#!/usr/bin/env python3
"""Build a standalone dry-angular-gravel training pit (3.0 x 3.0 m).

Reuses the v0.5 P06-inspired concrete curb + weathered slate coping generator
and replaces the rippled sand with a new compacted-fines bed plus tens of thousands
of individually coloured, faceted angular stones.  The result is centred at the
origin, sits on z = 0, and is exported as one self-contained GLB.

Run with Blender 5.2.4 (headless is fine):
  Blender -b --factory-startup --python tools/build_gravel_pit.py -- \
      --out-glb exports/gravel_pit.glb --out-blend build/gravel_pit.blend
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build_v05 as base  # noqa: E402  (shared v0.5 border generator + materials)

GRV = ROOT / "materials" / "gravel"
MATS_V05 = ROOT / "materials" / "v05"
TEMPLATES = GRV / "stone_templates.json"
BED_TILE_M = 0.42
RNG_SEED = 2026122409

# sRGB palette inspired by dry, dusty, angular crushed rock (not sampled from any
# copyrighted scan).  Weights bias toward warm tans/browns with grey and pale accents.
PALETTE_SRGB = [
    ((160, 132, 108), 15.0),  # warm sandstone tan
    ((126, 96, 79), 17.0),    # dry reddish brown
    ((182, 158, 134), 7.0),   # dusty pale tan
    ((99, 82, 71), 15.0),     # dark umber
    ((142, 132, 121), 11.0),  # warm grey
    ((91, 89, 86), 10.0),     # slate grey
    ((168, 134, 104), 10.0),  # ochre tan
    ((142, 108, 92), 7.0),    # muted terracotta brown
    ((121, 111, 101), 9.0),   # grey-brown
    ((194, 178, 154), 2.0),   # rare pale limestone
    ((78, 69, 64), 6.0),      # dark basaltic brown
    ((137, 121, 111), 5.0),   # taupe-grey
]
PALETTE = np.array([c for c, _ in PALETTE_SRGB], dtype=np.float64) / 255.0
PALETTE = np.where(PALETTE <= 0.04045, PALETTE / 12.92, ((PALETTE + 0.055) / 1.055) ** 2.4)
WEIGHTS = np.array([w for _, w in PALETTE_SRGB], dtype=np.float64)
WEIGHTS /= WEIGHTS.sum()


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-blend", default=str(ROOT / "build" / "gravel_pit.blend"))
    ap.add_argument("--out-glb", default=str(ROOT / "exports" / "gravel_pit.glb"))
    ap.add_argument("--report", default=str(ROOT / "build" / "gravel_pit_report.json"))
    return ap.parse_args(argv)


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


# ---------------------------------------------------------------------------
# Reused v0.5 border + new gravel bed
# ---------------------------------------------------------------------------


def gravel_bed_relief(x, y):
    """Gentle uneven fill level; no sand ripples.  Local metres."""
    two_pi = 2.0 * math.pi
    broad = (
        0.0048 * np.sin(two_pi * (x / 1.85 + 0.18 * np.sin(two_pi * y / 2.10)) + 0.45)
        + 0.0034 * np.sin(two_pi * (y / 1.45 + 0.12 * np.cos(two_pi * x / 1.75)) + 1.25)
        + 0.0015 * np.sin(two_pi * (x / 0.72 - y / 0.96) + 0.40)
    )
    return broad


def gravel_bed_height(x, y):
    """Absolute compacted-fines surface height; tapers into the curb."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    d = np.minimum(base.PIT_INNER_HALF - np.abs(x), base.PIT_INNER_HALF - np.abs(y))
    t = np.clip(d / 0.080, 0.0, 1.0)
    edge = t * t * (3.0 - 2.0 * t)
    return 0.081 + (0.086 + gravel_bed_relief(x, y) - 0.081) * edge


def make_gravel_materials():
    return {
        "concrete": base.make_textured(
            "V05_cast_concrete_curb", MATS_V05 / "concrete_basecolor.jpg", MATS_V05 / "concrete_normal.png",
            0.83, 0.0, 0.95, 0.4),
        "slate": base.make_textured(
            "V05_weathered_slate_coping", MATS_V05 / "concrete_slate_basecolor.jpg", MATS_V05 / "concrete_normal.png",
            0.72, 0.0, 0.9, 0.5),
        "fines": base.make_textured(
            "V07_gravel_compacted_warm_fines", GRV / "gravel_matrix_basecolor.jpg", GRV / "gravel_matrix_normal.png",
            0.90, 0.0, 1.35, 0.32),
    }


def make_stone_material():
    mat = bpy.data.materials.new("V07_dry_angular_stones__per_stone_vertex_tint")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.34
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.name = "GravelColor_per_corner"
    vc.layer_name = "GravelColor"
    vc.location = (-360, 160)
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    mat.diffuse_color = (0.55, 0.43, 0.34, 1.0)
    mat.use_backface_culling = True
    return mat


def make_fines_bed(coll, material):
    half_mesh = base.PIT_INNER_HALF + 0.004
    n = 161
    coords = np.linspace(-half_mesh, half_mesh, n)
    xv, yv = np.meshgrid(coords, coords, indexing="ij")
    zv = gravel_bed_height(xv, yv)
    verts = [(float(xv[i, j]), float(yv[i, j]), float(zv[i, j])) for i in range(n) for j in range(n)]
    faces = []
    for i in range(n - 1):
        for j in range(n - 1):
            a = i * n + j
            faces.append((a, a + n, a + n + 1, a + 1))
    mesh = bpy.data.meshes.new("GRAVEL_fines_bed_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    for p in mesh.polygons:
        p.use_smooth = True
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            i, j = divmod(vi, n)
            uv.data[li].uv = ((float(xv[i, j]) + half_mesh) / BED_TILE_M, (float(yv[i, j]) + half_mesh) / BED_TILE_M)
    mesh.update()
    obj = base.link_mesh("GRAVEL_PIT__compacted_fines_bed", mesh, coll)
    print("GRAVEL_BED", "z", round(float(zv.min()), 4), round(float(zv.max()), 4), "verts", len(mesh.vertices))
    return obj, float(zv.min()), float(zv.max())


# ---------------------------------------------------------------------------
# Scatter real angular stones, merged into one vertex-coloured mesh
# ---------------------------------------------------------------------------


def jittered_positions(rng, nx, ny, limit):
    sx, sy = 2.0 * limit / nx, 2.0 * limit / ny
    xs = -limit + (np.arange(nx) + 0.5) * sx
    ys = -limit + (np.arange(ny) + 0.5) * sy
    xx, yy = np.meshgrid(xs, ys, indexing="ij")
    xx = xx.ravel() + rng.uniform(-0.5, 0.5, nx * ny) * sx
    yy = yy.ravel() + rng.uniform(-0.5, 0.5, nx * ny) * sy
    return np.clip(xx, -limit, limit), np.clip(yy, -limit, limit)


def scatter_group(rng, templates, positions, radii, *, lift, buried, tilt, scales_rng, palette=WEIGHTS,
                  v_offset=0, max_top=None):
    """Transform convex stone templates; returns (verts, faces, corner_colours, stats)."""
    verts_parts, faces_parts, colors_parts = [], [], []
    v_off = v_offset
    zmin, zmax = 1e9, -1e9
    for (x, y), r in zip(positions, radii):
        tpl = templates[int(rng.integers(0, len(templates)))]
        tv = tpl["vertices"]
        tf = tpl["faces"]
        sx = rng.uniform(*scales_rng[0])
        sy = rng.uniform(*scales_rng[1])
        sz = rng.uniform(*scales_rng[2])
        yaw = rng.uniform(0.0, 2.0 * math.pi)
        tx = rng.uniform(*tilt)
        ty = rng.uniform(*tilt)
        R = rot_z(yaw) @ rot_y(ty) @ rot_x(tx)
        rel = ((tv * np.array([sx, sy, sz])) @ R.T) * r
        zlo, zhi = float(rel[:, 2].min()), float(rel[:, 2].max())
        h = 0.5 * (zhi - zlo)
        zbed = float(gravel_bed_height(x, y))
        f = rng.uniform(*buried)
        cz = zbed + lift + h * (1.0 - 2.0 * f)
        if max_top is not None and cz + zhi > max_top:
            cz = max_top - zhi
        world = rel + np.array([x, y, cz])
        zmin, zmax = min(zmin, zlo + cz), max(zmax, zhi + cz)
        # Palette + natural within-stone mottling.
        ci = int(rng.choice(len(PALETTE), p=palette))
        brightness = rng.uniform(0.74, 1.05)
        tint = np.clip(1.0 + rng.normal(0.0, 0.025, 3), 0.90, 1.10)
        base_col = np.clip(PALETTE[ci] * brightness * tint, 0.0, 1.0)
        vcol = base_col[None, :] * rng.uniform(0.88, 1.045, (len(tv), 1))
        # Slight per-facet variation is baked into the per-corner colours.
        cols = vcol[np.array(tf)].reshape(-1, 3) * np.repeat(rng.uniform(0.955, 1.045, len(tf)), 3)[:, None]
        rgba = np.ones((len(cols), 4), dtype=np.float32)
        rgba[:, :3] = np.clip(cols, 0.0, 1.0)
        verts_parts.append(world.astype(np.float32))
        faces_parts.append(np.array(tf, dtype=np.int32) + v_off)
        colors_parts.append(rgba)
        v_off += len(tv)
    return (np.vstack(verts_parts), np.vstack(faces_parts), np.vstack(colors_parts),
            {"stones": int(len(radii)), "triangles": int(sum(len(p) for p in faces_parts)), "zmin": zmin, "zmax": zmax})


def build_stones(coll, material):
    doc = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    rng = np.random.default_rng(RNG_SEED)
    groups = {g: [{"vertices": np.array(t["vertices"], dtype=np.float64), "faces": [tuple(f) for f in t["faces"]]} for t in ts] for g, ts in doc["groups"].items()}
    half = base.PIT_INNER_HALF
    parts = []
    # 1) Coarser crushed chunks form the lower, embedded layer.
    n1 = 78 * 78
    r1 = np.clip(rng.lognormal(math.log(0.0155), 0.27, n1), 0.0100, 0.0260)
    rmax1 = 0.0260 * 1.16 * 1.01
    px, py = jittered_positions(rng, 78, 78, half - rmax1 - 0.0015)
    v_offset = 0
    parts.append(scatter_group(rng, groups["chunks"], zip(px, py), r1, lift=0.0, buried=(0.32, 0.48), tilt=(-0.52, 0.52), scales_rng=((0.82, 1.16), (0.82, 1.16), (0.85, 1.15)), v_offset=v_offset, max_top=0.1265))
    v_offset += parts[-1][0].shape[0]
    # 2) Medium top gravel: denser, brighter, sits slightly proud of the coarse layer.
    nx, ny = 154, 154
    n2 = nx * ny
    r2 = np.clip(rng.lognormal(math.log(0.0078), 0.27, n2), 0.0042, 0.0155)
    rmax2 = 0.0155 * 1.18 * 1.01
    px, py = jittered_positions(rng, nx, ny, half - rmax2 - 0.0015)
    parts.append(scatter_group(rng, groups["chunks"], zip(px, py), r2, lift=0.0045, buried=(0.22, 0.38), tilt=(-0.60, 0.60), scales_rng=((0.80, 1.18), (0.80, 1.18), (0.85, 1.15)), v_offset=v_offset, max_top=0.1265))
    v_offset += parts[-1][0].shape[0]
    # 3) Sparse larger tabular slabs, like weathered dry rock fragments.
    ns = 18 * 18
    rs = np.clip(rng.lognormal(math.log(0.031), 0.24, ns), 0.020, 0.048)
    rmaxs = 0.048 * 1.18 * 1.01
    px, py = jittered_positions(rng, 18, 18, half - rmaxs - 0.0015)
    parts.append(scatter_group(rng, groups["slabs"], zip(px, py), rs, lift=0.0055, buried=(0.18, 0.32), tilt=(-0.30, 0.30), scales_rng=((0.82, 1.18), (0.82, 1.18), (0.90, 1.15)), v_offset=v_offset, max_top=0.1265))
    v_offset += parts[-1][0].shape[0]
    # 4) Fine angular grit fills the gaps and adds close-up detail.
    nx, ny = 144, 132
    n3 = nx * ny
    r3 = np.clip(rng.lognormal(math.log(0.0037), 0.30, n3), 0.0021, 0.0070)
    rmax3 = 0.0070 * 1.15 * 1.01
    px, py = jittered_positions(rng, nx, ny, half - rmax3 - 0.0015)
    parts.append(scatter_group(rng, groups["grit"], zip(px, py), r3, lift=0.0030, buried=(0.25, 0.45), tilt=(-1.0, 1.0), scales_rng=((0.80, 1.18), (0.80, 1.18), (0.85, 1.15)), v_offset=v_offset, max_top=0.1265))
    verts = np.vstack([p[0] for p in parts])
    faces = np.vstack([p[1] for p in parts])
    colors = np.vstack([p[2] for p in parts])
    stats = {"chunks_coarse": parts[0][3], "chunks_medium": parts[1][3], "slabs": parts[2][3], "fine_grit": parts[3][3]}
    print("GRAVEL_STONE_PARTS", stats, flush=True)
    mesh = bpy.data.meshes.new("GRAVEL_stones_mesh")
    mesh.from_pydata(verts.tolist(), [], faces.tolist())
    mesh.materials.append(material)
    attr = mesh.color_attributes.new(name="GravelColor", type="BYTE_COLOR", domain="CORNER")
    attr.data.foreach_set("color", colors.ravel())
    mesh.update()
    corrected = mesh.validate(verbose=False)
    print("GRAVEL_MESH_VALIDATE_CHANGED", corrected, flush=True)
    if corrected:
        raise RuntimeError("Stone mesh needed topology repair; inspect generator before export")
    obj = base.link_mesh("GRAVEL_PIT__dry_angular_stones", mesh, coll)
    print("GRAVEL_STONES_BUILT", len(verts), "verts", len(faces), "tris", flush=True)
    return obj, {"total_vertices": int(len(verts)), "total_triangles": int(len(faces)), "groups": stats, "bounds_z": [float(verts[:, 2].min()), float(verts[:, 2].max())]}


def main():
    args = parse_args()
    t0 = time.time()
    out_blend = Path(args.out_blend).resolve()
    out_glb = Path(args.out_glb).resolve()
    report_path = Path(args.report).resolve()
    for p in (out_blend.parent, out_glb.parent, report_path.parent):
        p.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Standalone Gravel Pit | Dry Angular Fill"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    bpy.context.preferences.filepaths.save_version = 0
    base.PIT_CENTER = Vector((0.0, 0.0, 0.0))
    coll = bpy.data.collections.new("ASSET_Gravel_Pit_3m")
    scene.collection.children.link(coll)
    mats = make_gravel_materials()
    stone_mat = make_stone_material()
    mats["sand"] = mats["fines"]
    # Exact same border generator as v0.5, now centred at the origin.
    border_parts = base.build_sandpit(mats, coll)
    curb, coping, old_sand = border_parts
    old_mesh = old_sand.data
    bpy.data.objects.remove(old_sand, do_unlink=True)
    bpy.data.meshes.remove(old_mesh)
    curb.name = "GRAVEL_PIT__concrete_curb"
    curb.data.name = "GRAVEL_PIT__concrete_curb_mesh"
    coping.name = "GRAVEL_PIT__slate_coping"
    coping.data.name = "GRAVEL_PIT__slate_coping_mesh"
    bed_obj, bed_zmin, bed_zmax = make_fines_bed(coll, mats["fines"])
    stones_obj, stone_stats = build_stones(coll, stone_mat)
    # Pack images for a self-contained .blend; the GLB embeds them as well.
    for img in bpy.data.images:
        if img.source == "FILE" and img.packed_file is None and img.filepath:
            img.pack()
    mesh_objs = [o for o in scene.objects if o.type == "MESH"]
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    bounds = base.bounds_of(mesh_objs)
    tri_total = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in mesh_objs)
    report = {
        "asset": "Standalone gravel-filled training pit",
        "version": "1.0",
        "kind": "procedural original; inspired by dry angular crushed-gravel references, not a Sketchfab scan mesh",
        "units": "m",
        "origin": "centre of pit footprint on ground plane",
        "outer_size_m": [base.PIT_OUTER, base.PIT_OUTER],
        "rim_top_z": 0.13,
        "inner_clear_m": 2.0 * base.PIT_INNER_HALF,
        "reused_from_v0.5": "P06-inspired concrete curb + weathered slate coping generator in tools/build_v05.py",
        "objects": [o.name for o in mesh_objs],
        "bounds": bounds,
        "bed": {"zmin": bed_zmin, "zmax": bed_zmax, "grid": 161, "tile_m": BED_TILE_M},
        "stones": stone_stats,
        "estimated_triangles": tri_total,
        "materials": [m.name for m in bpy.data.materials if m.users > 0],
        "images": [{"name": i.name, "size": list(i.size), "packed": i.packed_file is not None} for i in bpy.data.images if i.users > 0],
        "outputs": {"blend": str(out_blend), "glb": str(out_glb)},
    }
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)
    print("GRAVEL_BLEND_SAVED", out_blend, out_blend.stat().st_size, flush=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out_glb), export_format="GLB", use_selection=False, export_apply=False,
        export_yup=True, export_animations=False, export_cameras=False, export_lights=False,
        export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=False,
        export_extras=False, export_vertex_color="MATERIAL",
    )
    report["outputs"].update({
        "blend_bytes": out_blend.stat().st_size, "glb_bytes": out_glb.stat().st_size,
        "blend_sha256": hashlib.sha256(out_blend.read_bytes()).hexdigest(),
        "glb_sha256": hashlib.sha256(out_glb.read_bytes()).hexdigest(),
    })
    report["seconds"] = round(time.time() - t0, 1)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("GRAVEL_PIT_REPORT", json.dumps({"objects": len(mesh_objs), "triangles": tri_total, "bounds": bounds, "stones": stone_stats, "glb_bytes": out_glb.stat().st_size, "seconds": report["seconds"]}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
