#!/usr/bin/env python3
"""Build the v0.5 embodied-AI training zone inside the 15 x 30 m pavilion.

Run with Blender (tested with 5.2.4):
  Blender -b --factory-startup --python tools/build_v05.py -- \
      --shell-glb build/v0.4_final/debug_center.glb \
      --out-blend exports/debug_center.blend \
      --out-glb exports/debug_center.glb \
      --report exports/v05_build_report.json

Sources:
  * architecture: the archived v0.4 sculta + PBR shell (build/v0.4_final/)
  * Unitree R1, Go2 and Go2-W: official URDF + visual meshes from
    unitreerobotics/unitree_ros (BSD-3-Clause). The two Go2-W calf STLs are
    imported directly; DAE parts were converted to GLB beforehand with trimesh.
  * S02 stair and P06 sandpit: clean procedural training proxies modelled here
    (the selected Sketchfab downloads require authentication).
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
UNITREE = ROOT / "assets" / "unitree"
MATS = ROOT / "materials" / "v05"


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shell-glb", default=str(ROOT / "build" / "v0.4_final" / "debug_center.glb"))
    ap.add_argument("--out-blend", default=str(ROOT / "build" / "debug_center_v05_draft.blend"))
    ap.add_argument("--out-glb", default=str(ROOT / "build" / "debug_center_v05_draft.glb"))
    ap.add_argument("--report", default=str(ROOT / "build" / "v05_build_report.json"))
    ap.add_argument("--skip-r1", action="store_true")
    ap.add_argument("--skip-dogs", action="store_true")
    ap.add_argument("--skip-training", action="store_true")
    return ap.parse_args(argv)


def restore_shell_glass_flags(path):
    """Restore the v0.4 glass material fields Blender's exporter drops.

    Blender 5.2 exports the imported transmissive glass as doubleSided=false and
    omits specular defaults. The thin architectural panes must stay visible from
    both sides, so patch only the JSON chunk and leave the binary chunk intact.
    """
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and total == len(data)
    offset = 12
    chunks = []
    while offset < total:
        length, kind = struct.unpack_from("<I4s", data, offset)
        chunks.append((kind, data[offset + 8:offset + 8 + length]))
        offset += 8 + length
    assert chunks[0][0] == b"JSON" and chunks[1][0] == b"BIN\x00"
    doc = json.loads(chunks[0][1])
    glass = next(m for m in doc["materials"] if m["name"] == "low_iron_glass")
    glass["doubleSided"] = True
    exts = glass["extensions"]
    exts["KHR_materials_transmission"]["transmissionFactor"] = 0.95
    exts["KHR_materials_ior"]["ior"] = 1.52
    exts["KHR_materials_specular"] = {"specularFactor": 1.0, "specularColorFactor": [1.0, 1.0, 1.0]}
    exts["KHR_materials_volume"].update({"thicknessFactor": 0.024, "attenuationDistance": 0.15, "attenuationColor": [0.7, 0.92, 0.84]})
    glass["pbrMetallicRoughness"].update({"baseColorFactor": [0.955, 0.985, 0.965, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.02})
    payload = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    payload += b" " * ((4 - len(payload) % 4) % 4)
    body = struct.pack("<I4s", len(payload), b"JSON") + payload + b"".join(struct.pack("<I4s", len(p), k) + p for k, p in chunks[1:])
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


def srgb8(r, g, b):
    return (r / 255.0, g / 255.0, b / 255.0)


def linearize(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def make_paint(name, rgb8, roughness, metallic=0.0, coat=0.0, coat_rough=0.08, spec=0.5):
    """Create a plain Principled BSDF material. rgb8 is display sRGB 0-255."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = linearize(srgb8(*rgb8))
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    for key, value in (("Coat Weight", coat), ("Coat Roughness", coat_rough), ("Specular IOR Level", spec)):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = value
    mat.diffuse_color = (*lin, 1.0)
    return mat


def make_textured(name, basecolor, normal, roughness, metallic=0.0, normal_strength=1.0, spec=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "BaseColor_map"
    tex.location = (-480, 220)
    tex.image = load_image(basecolor, "sRGB")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if normal is not None:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.name = "Normal_map"
        ntex.location = (-720, -220)
        ntex.image = load_image(normal, "Non-Color")
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-360, -180)
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(ntex.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = (0.5, 0.5, 0.5, 1.0)
    return mat


def load_image(path, colorspace):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = colorspace
    if img.packed_file is None:
        img.pack()
    return img


def make_materials():
    m = {}
    m["steel"] = make_textured("V05_painted_steel_blue_grey", MATS / "painted_steel_basecolor.jpg", MATS / "painted_steel_normal.png", 0.46, 0.25, 1.0, 0.5)
    m["zinc"] = make_paint("V05_zinc_plated_bolts", (155, 161, 166), 0.30, 0.88)
    m["sand"] = make_textured("V05_sand_warm_beige", MATS / "sand_basecolor.jpg", MATS / "sand_normal.png", 0.80, 0.0, 1.45, 0.40)
    m["concrete"] = make_textured("V05_cast_concrete_curb", MATS / "concrete_basecolor.jpg", MATS / "concrete_normal.png", 0.83, 0.0, 0.95, 0.4)
    m["slate"] = make_textured("V05_weathered_slate_coping", MATS / "concrete_slate_basecolor.jpg", MATS / "concrete_normal.png", 0.72, 0.0, 0.9, 0.5)
    # Unitree quadrupeds: cleaner, shared materials replace the untextured DAE lambert colours.
    m["shell"] = make_paint("V05_Unitree_cool_grey_shell", (171, 177, 197), 0.36, 0.08, 0.28, 0.14)
    m["white"] = make_paint("V05_Unitree_warm_white", (234, 240, 238), 0.33, 0.04, 0.22, 0.12)
    m["dark"] = make_paint("V05_Unitree_dark_hardware", (26, 29, 34), 0.42, 0.20)
    m["rubber"] = make_paint("V05_Unitree_black_rubber", (18, 19, 21), 0.82, 0.0, spec=0.30)
    m["wheel"] = make_paint("V05_Go2W_wheel_graphite", (30, 32, 37), 0.48, 0.32, coat=0.1, spec=0.5)
    # R1 official URDF colours: dark, light_grey, white. Linkage markers A/B are
    # rendered as dark mechanical parts instead of the red/blue URDF debug colours.
    m["r1_dark"] = make_paint("V05_R1_dark_graphite", (48, 52, 59), 0.36, 0.26)
    m["r1_grey"] = make_paint("V05_R1_satin_light_grey", (174, 180, 186), 0.39, 0.12)
    m["r1_white"] = make_paint("V05_R1_ceramic_white", (238, 237, 230), 0.31, 0.03, 0.28, 0.12)
    return m


# ---------------------------------------------------------------------------
# Mesh helpers
# ---------------------------------------------------------------------------


def link_mesh(name, mesh, coll):
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def new_mesh_from_bm(bm, name, mat=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if mat is not None:
        mesh.materials.append(mat)
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    mesh.update()
    return mesh


def apply_box_uv(mesh, tile_m):
    """World-independent triplanar box projection into UVMap for tileable PBR maps."""
    uv = mesh.uv_layers.get("UVMap") or mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if ax == 0:
                u, v = co.y, co.z
            elif ax == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            uv.data[li].uv = (u / tile_m, v / tile_m)


def box_mesh(name, dims, mat, world_loc=(0, 0, 0), bevel=0.0, segments=2, tile_m=0.4, uv=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dims[0]
        v.co.y *= dims[1]
        v.co.z *= dims[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segments, affect="EDGES", profile=0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = new_mesh_from_bm(bm, name, mat)
    if uv:
        apply_box_uv(mesh, tile_m)
    mesh.transform(Matrix.Translation(Vector(world_loc)))
    return mesh


def prism_xz_mesh(name, polygon_xz, y_center, thickness, mat, tile_m=0.4):
    """Extrude a polygon in the X-Z plane along Y."""
    y0, y1 = y_center - thickness / 2.0, y_center + thickness / 2.0
    bm = bmesh.new()
    front = [bm.verts.new((x, y0, z)) for x, z in polygon_xz]
    back = [bm.verts.new((x, y1, z)) for x, z in polygon_xz]
    n = len(polygon_xz)
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=1, affect="EDGES", profile=0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = new_mesh_from_bm(bm, name, mat)
    apply_box_uv(mesh, tile_m)
    return mesh


def tube_segment(bm, p1, p2, radius, segs=20):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-9:
        return
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=length)
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mtx = Matrix.Translation((p1 + p2) * 0.5) @ rot
    for v in res["verts"]:
        v.co = mtx @ v.co


def sphere(bm, center, radius, subdivisions=2):
    res = bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    for v in res["verts"]:
        v.co += Vector(center)


def tubes_mesh(name, paths, radius, mat, tile_m=0.4, joints=True):
    bm = bmesh.new()
    for pts in paths:
        for a, b in zip(pts[:-1], pts[1:]):
            tube_segment(bm, a, b, radius, segs=20)
        if joints:
            # Keep the open tube ends flush with their end points (front foot
            # at floor level, rear end buried in the stringer); only round the elbows.
            for p in pts[1:-1]:
                sphere(bm, p, radius, subdivisions=2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = new_mesh_from_bm(bm, name, mat, smooth=True)
    apply_box_uv(mesh, tile_m)
    return mesh


def join_objects(objs, name):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    return obj


# ---------------------------------------------------------------------------
# S02-inspired stair proxy (painted steel, open bar grating)
# ---------------------------------------------------------------------------


STAIR_ORIGIN = Vector((4.48, 11.25, 0.0))


def build_stairs(mats, coll):
    steel = mats["steel"]
    zinc = mats["zinc"]
    steel_meshes = []
    bolt_meshes = []
    rise, going, n_treads = 0.16, 0.30, 5
    width = 1.16
    platform_depth = 0.42
    stringer_y = 0.605
    stringer_thickness = 0.045
    # Slope from the front foot to the rear top of the stair.
    dx, dz = 1.70, 0.84
    theta = math.atan2(dz, dx)
    length = math.hypot(dx, dz)
    direction = Vector((math.cos(theta), 0.0, math.sin(theta)))
    normal = Vector((-math.sin(theta), 0.0, math.cos(theta)))
    p0 = Vector((-0.02, 0.0, 0.077))
    p1 = p0 + direction * length
    depth = 0.17

    # Flat sloped side stringers, one per side.
    for side in (-1, 1):
        yc = side * stringer_y
        poly = []
        for base in (p0, p1):
            low = base - normal * depth * 0.5
            poly.append((low.x, low.z))
        for base in (p1, p0):
            high = base + normal * depth * 0.5
            poly.append((high.x, high.z))
        # Order: p0-low, p1-low, p1-high, p0-high (counter-clockwise in X-Z).
        mesh = prism_xz_mesh(f"STAIR_stringer_{side}", poly, yc, stringer_thickness, steel)
        mesh.transform(Matrix.Translation(STAIR_ORIGIN))
        steel_meshes.append(link_mesh(f"STAIR_stringer_{side}", mesh, coll))

    # Treads: first four are 0.30 m deep, the fifth is the top landing.
    for i in range(1, n_treads + 1):
        ztop = rise * i
        x_start = (i - 1) * going
        x_end = i * going if i < n_treads else (n_treads - 1) * going + platform_depth
        depth_i = x_end - x_start
        xc = (x_start + x_end) * 0.5
        # Blue-grey nosing bar at the front of each tread.
        parts = [
            ("nosing", (0.055, width, 0.042), (x_start + 0.0275, 0.0, ztop - 0.021), 0.007, 2),
            ("rear", (0.035, width, 0.030), (x_end - 0.0175, 0.0, ztop - 0.018), 0.004, 1),
            ("left", (depth_i - 0.07, 0.032, 0.032), (xc, width * 0.5 - 0.016, ztop - 0.018), 0.004, 1),
            ("right", (depth_i - 0.07, 0.032, 0.032), (xc, -width * 0.5 + 0.016, ztop - 0.018), 0.004, 1),
        ]
        for nm, dims, loc, bevel, segs in parts:
            mesh = box_mesh(f"STAIR_{i:02d}_{nm}", dims, steel, Vector(loc) + STAIR_ORIGIN, bevel=bevel, segments=segs, tile_m=0.4)
            steel_meshes.append(link_mesh(f"STAIR_{i:02d}_{nm}", mesh, coll))
        # Dense longitudinal bearing bars: these leave real gaps and read as open grating.
        n_bars = 19
        inner_width = width - 0.085
        bar_len = depth_i - 0.085
        for b in range(n_bars):
            y = -inner_width * 0.5 + inner_width * b / (n_bars - 1)
            mesh = box_mesh(
                f"STAIR_{i:02d}_bearing_{b:02d}",
                (bar_len, 0.0115, 0.026),
                steel,
                Vector((xc, y, ztop - 0.016)) + STAIR_ORIGIN,
                bevel=0.0018,
                segments=1,
                tile_m=0.4,
            )
            steel_meshes.append(link_mesh(f"STAIR_{i:02d}_bearing_{b:02d}", mesh, coll))
        # A few slim cross rods tie the grating together.
        for k in range(5):
            xrod = x_start + 0.07 + k * (depth_i - 0.14) / 4.0
            bm = bmesh.new()
            tube_segment(bm, (xrod, -inner_width * 0.5, ztop - 0.010), (xrod, inner_width * 0.5, ztop - 0.010), 0.0052, segs=12)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mesh = new_mesh_from_bm(bm, f"STAIR_{i:02d}_crossrod_{k}", steel, smooth=True)
            apply_box_uv(mesh, 0.4)
            mesh.transform(Matrix.Translation(STAIR_ORIGIN))
            steel_meshes.append(link_mesh(f"STAIR_{i:02d}_crossrod_{k}", mesh, coll))

    # Rear support legs under the landing, with a cross member and foot plates.
    for side in (-1, 1):
        y = side * stringer_y
        for nm, dims, loc, bevel in (
            ("rear_leg", (0.065, 0.065, 0.80), (1.60, y, 0.40), 0.009),
            ("rear_crossbar", (0.06, 1.18, 0.06), (1.60, 0.0, 0.755), 0.009),
            ("rear_foot", (0.13, 0.11, 0.022), (1.60, y, 0.011), 0.005),
        ):
            mesh = box_mesh(f"STAIR_{nm}_{side}", dims, steel, Vector(loc) + STAIR_ORIGIN, bevel=bevel, segments=2, tile_m=0.4)
            steel_meshes.append(link_mesh(f"STAIR_{nm}_{side}", mesh, coll))

    # Bent tubular handrails: front upright -> sloped rail -> tall rear upright.
    paths = []
    for side in (-1, 1):
        y = side * stringer_y
        paths.append([(-0.02, y, 0.0), (-0.02, y, 1.04), (1.68, y, 1.88), (1.68, y, 0.89)])
    rail_mesh = tubes_mesh("STAIR_handrails", paths, 0.022, steel, tile_m=0.4, joints=True)
    rail_mesh.transform(Matrix.Translation(STAIR_ORIGIN))
    steel_meshes.append(link_mesh("STAIR_handrails", rail_mesh, coll))

    # Zinc-plated bolt heads on the outside of each stringer at every tread, plus
    # round foot flanges for the front handrail uprights.
    bm = bmesh.new()
    for i in range(1, n_treads + 1):
        x = (i - 1) * going + 0.055
        z = rise * i - 0.022
        for side in (-1, 1):
            y_in = side * (stringer_y + stringer_thickness * 0.5 - 0.002)
            y_out = side * (stringer_y + stringer_thickness * 0.5 + 0.011)
            tube_segment(bm, (x, y_in, z), (x, y_out, z), 0.0135, segs=14)
    for side in (-1, 1):
        y = side * stringer_y
        # Flange discs sit on the floor; vertical cylinder from z=0.0 to 0.019.
        tube_segment(bm, (-0.02, y, 0.0), (-0.02, y, 0.019), 0.048, segs=24)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bolt_mesh = new_mesh_from_bm(bm, "STAIR_zinc_hardware", zinc, smooth=True)
    apply_box_uv(bolt_mesh, 0.4)
    bolt_mesh.transform(Matrix.Translation(STAIR_ORIGIN))
    bolt_meshes.append(link_mesh("STAIR_zinc_hardware", bolt_mesh, coll))

    body = join_objects(steel_meshes, "S02_Industrial_Stairs_PROXY__painted_steel")
    hardware = join_objects(bolt_meshes, "S02_Industrial_Stairs_PROXY__zinc_hardware")
    print("STAIR_BUILT", len(body.data.polygons), "polys +", len(hardware.data.polygons), "hardware polys")
    return [body, hardware]


# ---------------------------------------------------------------------------
# P06-inspired sandpit proxy (concrete curb, slate coping, rippled sand)
# ---------------------------------------------------------------------------


PIT_CENTER = Vector((3.95, 6.15, 0.0))
PIT_OUTER = 3.0
PIT_BORDER = 0.16
PIT_INNER_HALF = (PIT_OUTER - 2.0 * PIT_BORDER) * 0.5
SAND_TILE_M = 0.52


def sand_relief_local(x, y):
    """Smooth dunes + warped aeolian ripples + medium lumps, in metres."""
    two_pi = 2.0 * math.pi
    broad = (
        0.0095 * np.sin(two_pi * (x / 1.65 + 0.23 * np.sin(two_pi * y / 1.9)) + 0.4)
        + 0.0060 * np.sin(two_pi * (y / 1.25 + 0.15 * np.cos(two_pi * x / 1.7)) + 1.3)
        + 0.0025 * np.sin(two_pi * (x / 0.8 - y / 1.05) + 0.6)
    )
    theta = math.radians(24.0)
    along = x * math.cos(theta) + y * math.sin(theta)
    warp = 0.042 * np.sin(two_pi * y / 0.62 + 1.3 * np.sin(two_pi * x / 0.95)) + 0.022 * np.sin(two_pi * x / 0.38 + 0.6)
    phase = two_pi * (along + warp) / 0.105
    # Slightly asymmetric crests with broader troughs, like wind-worked sand.
    ripple = np.sin(phase) + 0.32 * np.sin(2.0 * phase + 0.7) + 0.14 * np.sin(3.0 * phase + 0.2)
    amp = 0.0120 * (0.72 + 0.28 * np.sin(two_pi * (x / 1.2 - y / 1.4) + 0.9))
    ripples = amp * ripple
    # Only a trace of irregularity; too much made the surface read as patchy clay.
    lumps = 0.0016 * np.sin(two_pi * x / 0.19 + 0.8 * np.sin(two_pi * y / 0.23)) * np.cos(two_pi * y / 0.27 + 0.4 * np.sin(two_pi * x / 0.31))
    return 0.086 + broad + ripples + lumps


def sand_height_local(x, y):
    """Absolute sand surface height, with a smooth taper into the curb."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    d = np.minimum(PIT_INNER_HALF - np.abs(x), PIT_INNER_HALF - np.abs(y))
    t = np.clip(d / 0.085, 0.0, 1.0)
    edge = t * t * (3.0 - 2.0 * t)
    return 0.086 + (sand_relief_local(x, y) - 0.086) * edge


def sand_world_height(world_x, world_y):
    return float(sand_height_local(world_x - PIT_CENTER.x, world_y - PIT_CENTER.y))


def build_sandpit(mats, coll):
    concrete, slate, sand = mats["concrete"], mats["slate"], mats["sand"]
    concrete_parts = []
    slate_parts = []
    half = PIT_OUTER * 0.5
    bw = PIT_BORDER
    # Lower cast-concrete curb: two long sides + two short ends (no overlapping volumes).
    for side in (-1, 1):
        # long sides along X
        loc = PIT_CENTER + Vector((0.0, side * (half - bw * 0.5), 0.0525))
        concrete_parts.append(link_mesh("PIT_curb_long", box_mesh("PIT_curb_long", (PIT_OUTER, bw, 0.105), concrete, loc, bevel=0.012, segments=2, tile_m=0.8), coll))
        # short sides along Y, length excludes the two long strips
        loc = PIT_CENTER + Vector((side * (half - bw * 0.5), 0.0, 0.0525))
        concrete_parts.append(link_mesh("PIT_curb_short", box_mesh("PIT_curb_short", (bw, PIT_OUTER - 2.0 * bw, 0.105), concrete, loc, bevel=0.012, segments=2, tile_m=0.8), coll))
    # Dark weathered slate coping on top of the curb.
    for side in (-1, 1):
        loc = PIT_CENTER + Vector((0.0, side * (half - bw * 0.5), 0.116))
        slate_parts.append(link_mesh("PIT_coping_long", box_mesh("PIT_coping_long", (PIT_OUTER, bw, 0.028), slate, loc, bevel=0.007, segments=2, tile_m=0.8), coll))
        loc = PIT_CENTER + Vector((side * (half - bw * 0.5), 0.0, 0.116))
        slate_parts.append(link_mesh("PIT_coping_short", box_mesh("PIT_coping_short", (bw, PIT_OUTER - 2.0 * bw, 0.028), slate, loc, bevel=0.007, segments=2, tile_m=0.8), coll))
    curb = join_objects(concrete_parts, "P06_Sandpit_PROXY__concrete_curb")
    coping = join_objects(slate_parts, "P06_Sandpit_PROXY__slate_coping")

    # Rippled heightfield. Extends 5 mm under the inner curb face to hide any seam.
    half_mesh = PIT_INNER_HALF + 0.005
    n = 181
    coords = np.linspace(-half_mesh, half_mesh, n)
    xv, yv = np.meshgrid(coords, coords, indexing="ij")
    zv = sand_height_local(xv, yv)
    verts = [(float(PIT_CENTER.x + xv[i, j]), float(PIT_CENTER.y + yv[i, j]), float(zv[i, j])) for i in range(n) for j in range(n)]
    faces = []
    for i in range(n - 1):
        for j in range(n - 1):
            a = i * n + j
            faces.append((a, a + n, a + n + 1, a + 1))
    mesh = bpy.data.meshes.new("PIT_sand_surface")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(sand)
    for p in mesh.polygons:
        p.use_smooth = True
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            i, j = divmod(vi, n)
            uv.data[li].uv = ((float(xv[i, j]) + half_mesh) / SAND_TILE_M, (float(yv[i, j]) + half_mesh) / SAND_TILE_M)
    mesh.update()
    sand_obj = link_mesh("P06_Sandpit_PROXY__rippled_sand", mesh, coll)
    print("SANDPIT_BUILT", "sand z", round(float(zv.min()), 4), round(float(zv.max()), 4), "verts", len(mesh.vertices))
    return [curb, coping, sand_obj]


# ---------------------------------------------------------------------------
# Official Unitree URDF assembly
# ---------------------------------------------------------------------------


def parse_xyz(text, default=(0.0, 0.0, 0.0)):
    if not text:
        return default
    return tuple(float(v) for v in text.split())


def origin_matrix(el):
    if el is None:
        return Matrix.Identity(4)
    xyz = parse_xyz(el.attrib.get("xyz"))
    rpy = parse_xyz(el.attrib.get("rpy"))
    return Matrix.Translation(Vector(xyz)) @ Euler(rpy, "XYZ").to_matrix().to_4x4()


def load_urdf(path):
    root = ET.parse(path).getroot()
    links = {l.attrib["name"]: l for l in root.findall("link")}
    joints = {}
    for j in root.findall("joint"):
        joints[j.find("child").attrib["link"]] = j
    return links, joints


def fk_rest(links, joints):
    """Return link -> 4x4 transform in the root link frame (all joint angles zero)."""
    world = {}
    def solve(name):
        if name in world:
            return world[name]
        j = joints.get(name)
        if j is None:
            world[name] = Matrix.Identity(4)
        else:
            parent = j.find("parent").attrib["link"]
            world[name] = solve(parent) @ origin_matrix(j.find("origin"))
        return world[name]
    for name in links:
        solve(name)
    return world


def import_as_mesh(path, kind, rotate_x_minus90=False, smooth_angle=35.0):
    """Import one GLB/STL and return its baked mesh datablocks (detached objects)."""
    before = set(bpy.data.objects)
    if kind == "glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.wm.stl_import(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    new.sort(key=lambda o: o.name)
    result = []
    rot = Matrix.Rotation(-math.pi / 2.0, 4, "X") if rotate_x_minus90 else Matrix.Identity(4)
    for o in new:
        mesh = o.data.copy()
        mesh.transform(rot @ o.matrix_world)
        if smooth_angle is not None:
            for p in mesh.polygons:
                p.use_smooth = True
            try:
                mesh.set_sharp_from_angle(angle=math.radians(smooth_angle))
            except Exception:
                pass
        result.append((mesh, o))
    for o in new:
        old_mesh = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if old_mesh.users == 0:
            bpy.data.meshes.remove(old_mesh)
    return [m for m, _ in result]


def instantiate_link(templates, mat_keys, mats, name, coll, world_matrix):
    objs = []
    for i, (mesh, key) in enumerate(zip(templates, mat_keys)):
        m = mesh.copy()
        m.materials.clear()
        m.materials.append(mats[key])
        o = link_mesh(f"{name}_{i}", m, coll)
        o.matrix_world = world_matrix
        objs.append(o)
    obj = join_objects(objs, name)
    obj.matrix_world = world_matrix
    return obj


def build_r1(mats, coll, placement_xy=(4.13, 11.25), yaw=0.0):
    urdf = UNITREE / "r1" / "R1.urdf"
    links, joints = load_urdf(urdf)
    world = fk_rest(links, joints)
    mat_map = {"white": "r1_white", "light_grey": "r1_grey", "dark": "r1_dark", "A": "r1_dark", "B": "r1_dark"}
    objs = []
    for lname, link in links.items():
        vis = link.find("visual")
        if vis is None:
            continue
        mesh_el = vis.find("geometry/mesh")
        if mesh_el is None:
            continue
        rel = mesh_el.attrib["filename"]
        mesh_path = (urdf.parent / rel).resolve()
        if not mesh_path.exists():
            raise FileNotFoundError(mesh_path)
        templates = import_as_mesh(mesh_path, "stl", rotate_x_minus90=False, smooth_angle=32.0)
        if len(templates) != 1:
            raise RuntimeError(f"Expected one mesh from {mesh_path}, got {len(templates)}")
        mat_el = vis.find("material")
        mkey = mat_map.get(mat_el.attrib.get("name") if mat_el is not None else "white", "r1_white")
        T_visual = world[lname] @ origin_matrix(vis.find("origin"))
        obj = instantiate_link(templates, [mkey], mats, f"UNITREE_R1__{lname}", coll, T_visual)
        objs.append(obj)
    # Compute rest bounds and place the feet on the floor.
    zmin = min((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)
    T_place = Matrix.Translation(Vector((placement_xy[0], placement_xy[1], -zmin))) @ Matrix.Rotation(yaw, 4, "Z")
    for o in objs:
        o.matrix_world = T_place @ o.matrix_world
    print("R1_BUILT", len(objs), "links, rest zmin", round(zmin, 6))
    return objs


def build_go2_family(kind, mats, coll):
    """Assemble official Go2 or Go2-W URDF in its all-zero rest pose."""
    if kind == "go2":
        urdf = UNITREE / "go2" / "go2_description.urdf"
        conv = UNITREE / "converted" / "go2"
        calf_source = "glb"
    elif kind == "go2w":
        urdf = UNITREE / "go2w" / "go2w_description.urdf"
        conv = UNITREE / "converted" / "go2w"
        calf_source = "stl"
    else:
        raise ValueError(kind)
    links, joints = load_urdf(urdf)
    world = fk_rest(links, joints)

    # part -> (filename, per-material mapping, source kind)
    if kind == "go2":
        specs = {
            "base": ("base.glb", ["shell", "white", "dark", "dark", "dark"], "glb"),
            "hip": ("hip.glb", ["shell", "white"], "glb"),
            "thigh": ("thigh.glb", ["shell", "white"], "glb"),
            "thigh_mirror": ("thigh_mirror.glb", ["shell", "white"], "glb"),
            "calf": ("calf.glb", ["rubber", "shell"], "glb"),
            "calf_mirror": ("calf_mirror.glb", ["rubber", "shell"], "glb"),
            "foot": ("foot.glb", ["rubber"], "glb"),
        }
    else:
        specs = {
            "base": ("base.glb", ["shell", "white", "dark", "dark", "dark"], "glb"),
            "hip": ("hip.glb", ["shell", "white"], "glb"),
            "thigh": ("thigh.glb", ["shell", "white"], "glb"),
            "thigh_mirror": ("thigh_mirror.glb", ["shell", "white"], "glb"),
            "calf": ("../../go2w/dae/calf.stl", ["shell"], "stl"),
            "calf_mirror": ("../../go2w/dae/calf_mirror.stl", ["shell"], "stl"),
            "left_wheel": ("left_wheel.glb", ["wheel"], "glb"),
            "right_wheel": ("right_wheel.glb", ["wheel"], "glb"),
        }
    templates = {}
    for part, (fn, mat_keys, src) in specs.items():
        path = (conv / fn).resolve()
        if not path.exists():
            raise FileNotFoundError(path)
        meshes = import_as_mesh(path, src, rotate_x_minus90=(src == "glb"), smooth_angle=38.0)
        if len(meshes) != len(mat_keys):
            raise RuntimeError(f"{kind}/{part}: expected {len(mat_keys)} submeshes from {path}, got {len(meshes)}")
        templates[part] = (meshes, mat_keys)

    # Visual link -> template part. All four legs use the same official meshes,
    # with left/right mirrored variants where the URDF names them separately.
    def visual_part(lname):
        if lname == "base":
            return "base"
        prefix = lname[:2]
        suffix = lname[2:].lstrip("_")
        # FL_hip, FL_thigh, FL_calf, FL_foot (Go2), FL_foot (Go2-W wheel link)
        if suffix in ("hip", "thigh", "calf", "foot"):
            return suffix
        return None

    objs = []
    for lname, link in links.items():
        vis = link.find("visual")
        if vis is None:
            continue
        part = visual_part(lname)
        if part is None:
            print("GO2_SKIP_VISUAL", kind, lname)
            continue
        if kind == "go2":
            # calf_mirror and thigh_mirror are the mirrored physical meshes.
            if part == "calf" and lname.startswith(("FR", "RR")):
                use_part = "calf_mirror"
            elif part == "thigh" and lname.startswith(("FR", "RR")):
                use_part = "thigh_mirror"
            else:
                use_part = part
        else:
            # Go2-W URDF has separate visual filenames per link for thighs/wheels.
            if part == "thigh" and lname.startswith(("FR", "RR")):
                use_part = "thigh_mirror"
            elif part == "foot":
                # The continuous wheel joint child is FL_foot / FR_foot / RL_foot / RR_foot.
                if lname.startswith(("FL", "RL")):
                    use_part = "left_wheel"
                else:
                    use_part = "right_wheel"
            elif part == "calf" and lname.startswith(("FR", "RR")):
                use_part = "calf_mirror"
            else:
                use_part = part
        meshes, mat_keys = templates[use_part]
        T_visual = world[lname] @ origin_matrix(vis.find("origin"))
        obj = instantiate_link(meshes, mat_keys, mats, f"UNITREE_{kind.upper()}__{lname}", coll, T_visual)
        objs.append(obj)
    return objs, world


def place_robot(objs, coll, xy, yaw_deg, ground_z, label):
    zmin = min((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)
    xmin = min((o.matrix_world @ Vector(c)).x for o in objs for c in o.bound_box)
    xmax = max((o.matrix_world @ Vector(c)).x for o in objs for c in o.bound_box)
    ymin = min((o.matrix_world @ Vector(c)).y for o in objs for c in o.bound_box)
    ymax = max((o.matrix_world @ Vector(c)).y for o in objs for c in o.bound_box)
    print(label, "rest local bounds", [round(v, 6) for v in (xmin, xmax, ymin, ymax, zmin)])
    T_place = Matrix.Translation(Vector((xy[0], xy[1], ground_z - zmin))) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
    for o in objs:
        o.matrix_world = T_place @ o.matrix_world
    return {"objects": len(objs), "xy": [xy[0], xy[1]], "yaw_deg": yaw_deg, "ground_z": ground_z, "rest_zmin": zmin}


def bounds_of(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return {
        "min": [round(min(p[i] for p in pts), 5) for i in range(3)],
        "max": [round(max(p[i] for p in pts), 5) for i in range(3)],
    }


def main():
    args = parse_args()
    out_blend = Path(args.out_blend).resolve()
    out_glb = Path(args.out_glb).resolve()
    report_path = Path(args.report).resolve()
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Robot Debug Center v0.5 | Embodied AI Training Zone"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    bpy.context.preferences.filepaths.save_version = 0

    # 1) Existing 15 x 30 m PBR pavilion.
    bpy.ops.import_scene.gltf(filepath=str(Path(args.shell_glb).resolve()))
    shell_objs = [o for o in scene.objects if o.type == "MESH"]
    arch = bpy.data.collections.new("01_Architecture__15x30_shell")
    scene.collection.children.link(arch)
    for o in shell_objs:
        arch.objects.link(o)
    for o in list(shell_objs):
        scene.collection.objects.unlink(o)
    print("SHELL_IMPORTED", len(shell_objs), "mesh objects")

    mats = make_materials()
    report = {"version": "0.5.0", "units": "m", "shell": {"mesh_objects": len(shell_objs), "bounds": bounds_of(shell_objs)}, "assets": {}}

    # 2) Procedural training assets.
    if not args.skip_training:
        stair_col = bpy.data.collections.new("05_Training_S02_Industrial_Stairs_PROXY")
        scene.collection.children.link(stair_col)
        stair_objs = build_stairs(mats, stair_col)
        pit_col = bpy.data.collections.new("06_Training_P06_Sandpit_PROXY")
        scene.collection.children.link(pit_col)
        pit_objs = build_sandpit(mats, pit_col)
        report["assets"]["S02_stairs_proxy"] = {"kind": "procedural proxy inspired by Sketchfab S02; not the original mesh", "objects": [o.name for o in stair_objs], "bounds": bounds_of(stair_objs)}
        report["assets"]["P06_sandpit_proxy"] = {"kind": "procedural proxy inspired by Sketchfab P06; not the original mesh", "center_xy": [PIT_CENTER.x, PIT_CENTER.y], "outer_size_m": PIT_OUTER, "inner_clear_m": 2.0 * PIT_INNER_HALF, "rim_top_z": 0.13, "objects": [o.name for o in pit_objs], "bounds": bounds_of(pit_objs)}

    # 3) Official Unitree robots.
    if not args.skip_r1:
        r1_col = bpy.data.collections.new("02_Unitree_R1_humanoid")
        scene.collection.children.link(r1_col)
        r1_objs = build_r1(mats, r1_col, placement_xy=(4.13, 11.25), yaw=0.0)
        report["assets"]["Unitree_R1"] = {"source": "unitreerobotics/unitree_ros r1/R1.urdf @743b282", "pose": "all joints zero (rest pose)", "objects": len(r1_objs), "bounds": bounds_of(r1_objs)}

    if not args.skip_dogs:
        go2_col = bpy.data.collections.new("03_Unitree_Go2_quadruped")
        scene.collection.children.link(go2_col)
        go2_objs, _ = build_go2_family("go2", mats, go2_col)
        go2_pos = (3.46, 5.68)
        gz = sand_world_height(*go2_pos) if not args.skip_training else 0.086
        info = place_robot(go2_objs, go2_col, go2_pos, -150.0, gz, "GO2_PLACED")
        info.update({"source": "unitreerobotics/unitree_ros go2_description.urdf @743b282", "pose": "all joints zero (rest pose)", "bounds": bounds_of(go2_objs)})
        report["assets"]["Unitree_Go2"] = info

        go2w_col = bpy.data.collections.new("04_Unitree_Go2W_wheeled_quadruped")
        scene.collection.children.link(go2w_col)
        go2w_objs, _ = build_go2_family("go2w", mats, go2w_col)
        go2w_pos = (6.05, 6.30)
        info = place_robot(go2w_objs, go2w_col, go2w_pos, -166.0, 0.0, "GO2W_PLACED")
        info.update({"source": "unitreerobotics/unitree_ros go2w_description.urdf @743b282", "pose": "all joints zero (rest pose)", "bounds": bounds_of(go2w_objs)})
        report["assets"]["Unitree_Go2W"] = info

    # Pack all external file images for a self-contained .blend.
    for img in bpy.data.images:
        if img.source == "FILE" and img.packed_file is None and img.filepath:
            img.pack()

    mesh_objs = [o for o in scene.objects if o.type == "MESH"]
    report["scene"] = {
        "mesh_objects": len(mesh_objs),
        "materials": sorted({slot.material.name for o in mesh_objs for slot in o.material_slots if slot.material}),
        "packed_images": sum(1 for i in bpy.data.images if i.packed_file is not None),
        "triangles_est": sum(len(o.data.loop_triangles) if o.data.loop_triangles else sum(len(p.vertices) - 2 for p in o.data.polygons) for o in mesh_objs),
        "overall_bounds": bounds_of(mesh_objs),
    }

    # Drop temporary source datablocks left by the import-and-join helpers so
    # the editable .blend only exposes the materials and meshes actually used.
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)
    print("BLEND_SAVED", out_blend, out_blend.stat().st_size)
    bpy.ops.export_scene.gltf(
        filepath=str(out_glb),
        export_format="GLB",
        use_selection=False,
        export_apply=False,
        export_yup=True,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
        export_materials="EXPORT",
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_extras=False,
    )
    restore_shell_glass_flags(out_glb)
    def rel(path):
        try:
            return str(path.relative_to(ROOT))
        except ValueError:
            return str(path)

    report["outputs"] = {"blend": rel(out_blend), "blend_bytes": out_blend.stat().st_size, "glb": rel(out_glb), "glb_bytes": out_glb.stat().st_size}
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("V05_BUILD_REPORT", json.dumps(report["scene"], ensure_ascii=False))


if __name__ == "__main__":
    main()
