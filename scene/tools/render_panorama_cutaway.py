#!/usr/bin/env python3
"""Render a wide elevated cutaway panorama of the 15x30m embodied AI training center.

Camera sits on the West (-X) elevated side looking East (+X):
  - Right (-Y): South teaching wall (86" screen) + 24 AI workstations (4 rows x 6 desks)
  - Center: green rubber mat, removable obstacles, bidirectional ramp, gravel/sand pit with Go2, stairs with R1, network cabinet
  - Left (+Y): North 5x4m manufacturing flexible-line sandbox
  - Foreground (-X): 6m storage cabinet
"""
from pathlib import Path
import sys
import bpy as b
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BLEND = ROOT / "exports" / "debug_center_north_5x4_24desks_approved_05-11.blend"
OUT_PNG = ROOT / "previews" / "panorama_cutaway.png"

sys.path.insert(0, str(ROOT / "tools"))
import render_v05 as rv


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    b.ops.wm.open_mainfile(filepath=str(BLEND), load_ui=False, use_scripts=False)
    scene = b.context.scene
    D = b.data

    # Log shell/wall objects for transparency
    wall_objs = [o.name for o in scene.objects if any(k in o.name.lower() for k in ("wall", "ceil", "roof", "glass", "curtain", "墙", "顶", "玻璃"))]
    print("WALL/SHELL OBJECTS:", wall_objs[:40])

    # Hide any West wall / ceiling if present so elevated -X camera has unobstructed cutaway view
    for o in scene.objects:
        nm = o.name.lower()
        if any(k in nm for k in ("west_wall", "ceiling", "roof", "西墙", "吊顶")):
            o.hide_render = True
            print("Hidden for cutaway:", o.name)

    stage = D.collections.new("PANORAMA_STAGE")
    scene.collection.children.link(stage)

    # Add subtle architectural backdrop walls matching room bounds so cutaway edge reads cleanly
    def add_wall(name, verts, color, rough=0.72):
        me = D.meshes.new(name)
        me.from_pydata(verts, [], [(0, 1, 2, 3)])
        ma = D.materials.new(name)
        ma.use_nodes = True
        bsdf = ma.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs[0].default_value = color
            bsdf.inputs["Roughness"].default_value = rough
        me.materials.append(ma)
        ob = D.objects.new(name, me)
        stage.objects.link(ob)
        return ob

    # Solid matte gray south wall behind the 86" teaching display (Y = -15.02)
    add_wall("Pano_SouthWall", [(7.55, -15.02, 0.0), (-7.55, -15.02, 0.0), (-7.55, -15.02, 4.55), (7.55, -15.02, 4.55)], (0.42, 0.44, 0.47, 1.0))

    # Clean bright daylight sky world (warm-neutral contrast against walls and glass)
    world = D.worlds.new("PanoramaWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.86, 0.87, 0.88, 1.0)
        bg.inputs[1].default_value = 0.85

    # Soft neutral overhead area lights spanning the 30m length (Y: -15..+15)
    rv.add_area(stage, "Pano_SouthKey", (0.0, -8.5, 9.2), (0.0, -8.5, 0.5), 11.0, 12.0, 1800.0, (0.98, 0.98, 1.0))
    rv.add_area(stage, "Pano_MidFill", (0.0, 0.5, 9.2), (0.0, 0.5, 0.5), 11.0, 10.0, 1600.0, (0.97, 0.96, 0.95))
    rv.add_area(stage, "Pano_NorthFill", (0.0, 9.5, 9.2), (0.0, 9.5, 0.5), 11.0, 10.0, 1500.0, (0.96, 0.98, 1.0))
    rv.add_area(stage, "Pano_FrontSoft", (-12.0, -1.0, 7.5), (1.0, -1.0, 1.0), 10.0, 22.0, 1400.0, (1.0, 0.98, 0.96))

    # Gentle directional sun for crisp but soft floor grounding shadows
    sun_data = D.lights.new("Pano_Sun", "SUN")
    sun = D.objects.new("Pano_Sun", sun_data)
    stage.objects.link(sun)
    sun.location = (-10.0, 6.0, 18.0)
    look_at(sun, (1.5, -2.0, 0.0))
    sun_data.energy = 1.6
    sun_data.angle = 0.22
    sun_data.color = (1.0, 0.97, 0.92)

    # Wide panoramic cutaway camera (West elevated -> East center)
    cam_data = D.cameras.new("PanoCutawayCam")
    cam = D.objects.new("PanoCutawayCam", cam_data)
    stage.objects.link(cam)
    scene.camera = cam
    cam_data.type = "PERSP"
    cam_data.sensor_width = 36.0
    cam_data.lens = 23.2
    cam_data.clip_start = 0.05
    cam_data.clip_end = 200.0

    cam.location = (-21.4, 0.15, 9.2)
    look_at(cam, (1.2, 0.0, 1.10))

    # Cycles CPU with denoising (clean architectural look, fast render)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.sample_clamp_indirect = 4.0

    # Wide 2.67:1 panoramic aspect matching the user's reference shot
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.15

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(OUT_PNG)
    b.ops.render.render(write_still=True)
    print("RENDERED SUCCESSFULLY:", OUT_PNG)


if __name__ == "__main__":
    main()
