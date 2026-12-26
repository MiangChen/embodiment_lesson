"""Three clean close-up views for client presentation."""
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy as b
from mathutils import Vector
ROOT=Path('/Users/miang/Documents/deepseek-harness/default-workspace/robot-debug-center')
BLEND=ROOT/'exports/debug_center_north_5x4_24desks_approved_05-11.blend'
OUT=ROOT/'build'/'closeups'; OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'))
import render_v05 as rv

def look_at(obj,target): obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
b.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
scene=b.context.scene
stage=b.data.collections.new('CLOSEUP_PREVIEW'); scene.collection.children.link(stage)
args=SimpleNamespace(sun='south',softboxes=False,no_stage_props=True)
rv.setup_world(scene); rv.setup_stage(scene,args,stage)
sun=b.data.objects.get('PREVIEW_Sun')
if sun:
 sun.location=(-10,-14,16); rv.look_at(sun,(0,2,0)); sun.data.energy=3.6; sun.data.angle=0.07; sun.data.color=(1.0,.91,.82)
rv.add_area(stage,'CloseFill',(-6,-8,7),(-2,0,0.7),7,5,650,(.84,.92,1.0))
rv.add_area(stage,'CloseWarm',(8,10,6),(2,8,0.7),7,5,450,(1.0,.88,.75))
camd=b.data.cameras.new('CloseupCamera'); cam=b.data.objects.new('CloseupCamera',camd); stage.objects.link(cam); scene.camera=cam
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_percentage=100; scene.render.resolution_x=1600; scene.render.resolution_y=1050
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.view_settings.exposure=-0.15
shots={
 '01_single_workbench': {'loc':(-7.0,-13.6,1.55),'target':(-4.8,-10.8,0.95),'lens':42},
 '02_limo_sandbox': {'loc':(-7.8,8.0,2.7),'target':(-3.25,11.65,0.55),'lens':34},
 '03_motion_humanoid_dog': {'loc':(9.6,2.8,2.65),'target':(4.25,8.35,0.72),'lens':32},
}
for key,sh in shots.items():
 cam.location=sh['loc']; look_at(cam,sh['target']); camd.lens=sh['lens']; scene.render.filepath=str(OUT/(key+'.png')); b.ops.render.render(write_still=True); print('WROTE',scene.render.filepath)
