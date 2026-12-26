#!/usr/bin/env python3
"""Render photoreal previews of the v0.5 15 x 30 m training-zone GLB with Blender Cycles.

The GLB is imported untouched. Everything created here (sky, sun, softboxes,
ground plane, camera) is preview-only staging and is NOT part of the deliverable.

Usage:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
      --python tools/render_preview.py -- --shot interior --out previews/hero.png \
      --width 1800 --height 1125 --samples 128
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "build" / "debug_center_v05_draft.glb"

# Blender world coordinates after glTF import: +X east, +Y north, +Z up.
# v0.4 footprint is 15 m (X) x 30 m (Y). NE glass corner sits at approximately
# (+7.44, +14.44). Open sides: west + south. Cameras were shifted south by 5 m
# relative to v0.3 to keep the same eye-level relationship to the shortened shell.
SHOTS = {
    # Overall view of the two training stations in the NE quadrant, all three robots.
    "overview": {"location": (1.0, 2.2, 2.15), "target": (4.35, 8.25, 0.60), "lens": 25.0},
    # R1 humanoid at the foot of the S02-inspired stair proxy, seen from SE.
    "stairs": {"location": (7.1, 7.5, 1.65), "target": (4.75, 11.05, 0.82), "lens": 27.0},
    # Go2 on the rippled sand, Go2-W on the porcelain tile outside the pit.
    "sandpit": {"location": (1.4, 3.1, 1.25), "target": (4.55, 6.1, 0.27), "lens": 30.0},
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", choices=sorted(SHOTS), default="overview")
    ap.add_argument("--glb", default=str(GLB))
    ap.add_argument("--out", default=str(ROOT / "previews" / "debug_center_v0.5_overview.png"))
    ap.add_argument("--width", type=int, default=1800)
    ap.add_argument("--height", type=int, default=1125)
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--exposure", type=float, default=0.0)
    ap.add_argument("--sun", choices=["south", "northeast", "west"], default="south")
    ap.add_argument("--device", choices=["GPU", "CPU"], default="CPU")
    ap.add_argument("--no-stage-props", action="store_true")
    ap.add_argument("--softboxes", action="store_true", help="experimental: add bright rectangular reflections on the glass")
    return ap.parse_args(argv)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def make_mesh_obj(name, verts, faces, collection):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def simple_mat(name, color, roughness, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def setup_world(scene):
    world = bpy.data.worlds.new("PreviewSky")
    world.use_nodes = True
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    bg.inputs["Strength"].default_value = 0.72
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    # Sky dome gradient: warm horizon haze -> pale blue -> deeper zenith blue.
    stops = [
        (0.00, (0.95, 0.83, 0.68)),
        (0.035, (0.82, 0.86, 0.92)),
        (0.14, (0.46, 0.64, 0.88)),
        (0.42, (0.18, 0.35, 0.68)),
        (1.00, (0.045, 0.11, 0.30)),
    ]
    first = cr.elements[0]
    first.position, first.color = stops[0][0], (*stops[0][1], 1.0)
    last = cr.elements[1]
    last.position, last.color = stops[-1][0], (*stops[-1][1], 1.0)
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = (*col, 1.0)
    return world


def add_area(collection, name, loc, target, size, size_y, energy, color):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size = size
    data.size_y = size_y
    data.energy = energy
    data.color = color
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    obj.visible_camera = False  # show as reflection on glass, not as a visible prop
    return obj


def setup_stage(scene, args, collection):
    # Preview-only plaza ground sitting just below the finished floor (z = 0).
    g = make_mesh_obj("PREVIEW_ground", [(-180, -180, 0), (180, -180, 0), (180, 180, 0), (-180, 180, 0)], [(0, 1, 2, 3)], collection)
    g.location.z = -0.052
    g.data.materials.append(simple_mat("PREVIEW_plaza_stone", (0.215, 0.205, 0.19), 0.62))

    # Directional sun. "south" is the reliable daylight key entering the open
    # south/west sides; "northeast" shines through the glass to test caustics.
    sun_data = bpy.data.lights.new("PREVIEW_Sun", "SUN")
    sun_data.energy = 4.6
    sun_data.color = (1.0, 0.84, 0.66)
    sun_data.angle = 0.032
    sun = bpy.data.objects.new("PREVIEW_Sun", sun_data)
    collection.objects.link(sun)
    if args.sun == "south":
        sun.location = (4.5, -24.0, 15.0)
        look_at(sun, (0.0, 2.0, 0.0))
    elif args.sun == "northeast":
        sun.location = (18.0, 27.0, 16.0)
        look_at(sun, (0.0, 0.0, 0.0))
    else:  # west
        sun.location = (-24.0, 4.0, 12.5)
        look_at(sun, (0.0, 0.0, 0.0))

    # Large softboxes placed outside the glazed faces. Their mirror images give
    # crisp, plausible window reflections on the low-iron glass.
    if args.softboxes:
        add_area(collection, "PREVIEW_EastSoftbox", (16.0, -9.0, 4.3), (7.44, -8.5, 3.1),
                 8.0, 4.0, 360.0, (0.88, 0.94, 1.0))
        add_area(collection, "PREVIEW_NorthSoftbox", (6.0, 25.44, 3.4), (2.5, 14.44, 2.8),
                 8.0, 3.6, 150.0, (1.0, 0.90, 0.78))
    add_area(collection, "PREVIEW_SkyFill", (-13.0, 12.0, 11.0), (2.0, -2.0, 1.0),
             12.0, 8.0, 240.0, (1.0, 0.92, 0.82))

    # A few restrained architectural context masses outside the glass, so the
    # panes read as transparent (not tinted panels): low garden walls/planters.
    if not args.no_stage_props:
        stone = simple_mat("PREVIEW_terrace_stone", (0.30, 0.285, 0.26), 0.7)
        dark = simple_mat("PREVIEW_planter_charcoal", (0.055, 0.06, 0.065), 0.55)
        green = bpy.data.materials.new("PREVIEW_foliage")
        green.use_nodes = True
        gb = green.node_tree.nodes.get("Principled BSDF")
        gb.inputs["Roughness"].default_value = 0.82
        gn = green.node_tree.nodes.new("ShaderNodeTexNoise")
        gn.inputs["Scale"].default_value = 9.0
        gn.inputs["Detail"].default_value = 5.0
        gn.inputs["Roughness"].default_value = 0.62
        gr = green.node_tree.nodes.new("ShaderNodeValToRGB")
        gr.color_ramp.elements[0].position = 0.30
        gr.color_ramp.elements[0].color = (0.025, 0.055, 0.018, 1.0)
        gr.color_ramp.elements[1].position = 0.72
        gr.color_ramp.elements[1].color = (0.115, 0.175, 0.065, 1.0)
        green.node_tree.links.new(gn.outputs["Fac"], gr.inputs["Fac"])
        green.node_tree.links.new(gr.outputs["Color"], gb.inputs["Base Color"])
        gbump = green.node_tree.nodes.new("ShaderNodeBump")
        gbump.inputs["Strength"].default_value = 0.35
        gbump.inputs["Distance"].default_value = 0.03
        green.node_tree.links.new(gn.outputs["Fac"], gbump.inputs["Height"])
        green.node_tree.links.new(gbump.outputs["Normal"], gb.inputs["Normal"])
        # Low linear garden wall parallel to east façade, seen through the glass.
        wall = make_mesh_obj("PREVIEW_garden_wall", [(-0.25, -12.8, 0), (0.25, -12.8, 0), (0.25, 12.8, 0), (-0.25, 12.8, 0),
                                                    (-0.25, -12.8, 0.55), (0.25, -12.8, 0.55), (0.25, 12.8, 0.55), (-0.25, 12.8, 0.55)],
                             [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], collection)
        wall.location = (13.5, 0, -0.05)
        wall.data.materials.append(stone)
        # Two long low charcoal planters + clipped shrubs (through east glazing).
        for iy, yy in enumerate((-10.8, -2.2, 6.4)):
            px, py = 11.0, yy
            planter = make_mesh_obj(f"PREVIEW_planter_{iy}", [(-0.65, -1.8, 0), (0.65, -1.8, 0), (0.65, 1.8, 0), (-0.65, 1.8, 0),
                                                             (-0.65, -1.8, 0.52), (0.65, -1.8, 0.52), (0.65, 1.8, 0.52), (-0.65, 1.8, 0.52)],
                                    [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], collection)
            planter.location = (px, py, -0.05)
            planter.data.materials.append(dark)
            for k in range(3):
                # Soft clipped hedge volumes, built with bmesh (no bpy.ops context dependency).
                bm = bmesh.new()
                bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.58 + 0.03 * ((k + iy) % 2))
                hmesh = bpy.data.meshes.new(f"PREVIEW_hedge_mesh_{iy}_{k}")
                bm.to_mesh(hmesh)
                bm.free()
                for poly in hmesh.polygons:
                    poly.use_smooth = True
                hmesh.materials.append(green)
                shrub = bpy.data.objects.new(f"PREVIEW_hedge_{iy}_{k}", hmesh)
                collection.objects.link(shrub)
                shrub.location = (px + 0.08 * ((k % 2) - 0.5), py - 1.06 + k * 1.06, 0.83 + 0.03 * ((k + 1) % 2))
                shrub.scale = (0.95, 1.55, 0.74)
                shrub.rotation_euler[2] = 0.25 * ((k + iy) % 3 - 1)


def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    # Import the deliverable GLB untouched.
    bpy.ops.import_scene.gltf(filepath=str(Path(args.glb).resolve()))

    # Optional sanity print of the imported floor world bounds.
    floor = bpy.data.objects.get("floor_slab")
    if floor:
        pts = [floor.matrix_world @ Vector(c) for c in floor.bound_box]
        print("FLOOR_WORLD_BOUNDS", tuple(round(min(p[i] for p in pts), 3) for i in range(3)), tuple(round(max(p[i] for p in pts), 3) for i in range(3)))

    preview_col = bpy.data.collections.new("PREVIEW_STAGE_only")
    scene.collection.children.link(preview_col)
    setup_world(scene)
    setup_stage(scene, args, preview_col)

    shot = SHOTS[args.shot]
    cam_data = bpy.data.cameras.new("PREVIEW_Camera")
    cam_data.lens = shot["lens"]
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam = bpy.data.objects.new("PREVIEW_Camera", cam_data)
    preview_col.objects.link(cam)
    cam.location = shot["location"]
    look_at(cam, shot["target"])
    scene.camera = cam

    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == "METAL"
    scene.cycles.device = args.device
    scene.cycles.samples = args.samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.018
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_use_gpu = True
    except Exception as exc:
        print("DENOISER_NOTE", exc)
    scene.cycles.max_bounces = 16
    scene.cycles.diffuse_bounces = 5
    scene.cycles.glossy_bounces = 8
    scene.cycles.transmission_bounces = 16
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.volume_bounces = 2
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.use_light_tree = True
    scene.cycles.caustics_reflective = True
    scene.cycles.caustics_refractive = True

    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.render.filepath = str(Path(args.out).resolve())
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception as exc:
        print("LOOK_NOTE", exc)
    scene.view_settings.exposure = args.exposure
    scene.view_settings.gamma = 1.0

    print("RENDER_SETUP", {"shot": args.shot, "out": scene.render.filepath, "size": [args.width, args.height], "samples": args.samples, "sun": args.sun})
    bpy.ops.render.render(write_still=True)
    print("RENDER_DONE", scene.render.filepath)


if __name__ == "__main__":
    main()
