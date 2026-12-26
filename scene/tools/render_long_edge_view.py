"""Render a clean interior photo from the 30 m long edge of the 15 x 30 m room."""
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy as b
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BLEND = ROOT / 'exports' / 'debug_center_north_5x4_24desks_approved_05-11.blend'
OUT = ROOT / 'build' / 'long_edge_view'
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / 'tools'))
import render_v05 as rv

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

b.ops.wm.open_mainfile(filepath=str(BLEND), load_ui=False, use_scripts=False)
scene = b.context.scene
stage = b.data.collections.new('LONG_EDGE_PREVIEW')
scene.collection.children.link(stage)
args = SimpleNamespace(sun='south', softboxes=False, no_stage_props=True)
rv.setup_world(scene)
rv.setup_stage(scene, args, stage)
# soften the daylight for an indoor showroom look
sun = b.data.objects.get('PREVIEW_Sun')
if sun:
    sun.location = (-15.0, -10.0, 14.0)
    rv.look_at(sun, (0.0, -2.0, 0.0))
    sun.data.energy = 2.8
    sun.data.angle = 0.08
    sun.data.color = (1.0, 0.93, 0.86)
rv.add_area(stage, 'LONG_EDGE_Fill', (-3.0, -1.0, 8.0), (0.0, -2.5, 0.8), 8.0, 5.0, 700.0, (0.82, 0.90, 1.0))
rv.add_area(stage, 'LONG_EDGE_BackFill', (7.0, 7.0, 6.0), (0.0, 1.0, 1.0), 8.0, 5.0, 500.0, (1.0, 0.90, 0.78))
cam_data = b.data.cameras.new('LongEdgeCamera')
cam = b.data.objects.new('LongEdgeCamera', cam_data)
stage.objects.link(cam)
scene.camera = cam
# west long edge, looking across the 15 m width into the room
cam.location = (-10.6, -2.0, 1.75)
look_at(cam, (0.0, -2.2, 1.10))
cam_data.lens = 28.0
cam_data.sensor_width = 36.0
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1800
scene.render.resolution_y = 1150
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -0.25
scene.render.filepath = str(OUT / 'long_edge_interior_test.png')
b.ops.render.render(write_still=True)
print('WROTE', scene.render.filepath)
