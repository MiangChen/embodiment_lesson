"""Render a perspective and top view of the placed sandbox using the v0.5 studio."""
import bpy as b,sys
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import render_v05 as v
D=b.data
W=R/'build/north_5x4'
W.mkdir(exist_ok=True,parents=True)
b.ops.wm.open_mainfile(filepath=str(R/'exports/debug_center_north_5x4.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
stage=D.collections.new('Preview');s.collection.children.link(stage)
v.setup_world(s)
v.setup_stage(s,SimpleNamespace(sun='south',softboxes=False,no_stage_props=True),stage)
sun=D.objects['PREVIEW_Sun'];sun.location=(-9,-3,16);v.look_at(sun,(0,9,0));sun.data.energy=4.1;sun.data.angle=.056;sun.data.color=(1,.898,.786)
v.add_area(stage,'Fill',(-1.6,9,7),(0,10,0),7,6,460,(.78,.89,1))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=8;s.cycles.transmission_bounces=6;s.cycles.transparent_max_bounces=8;s.cycles.sample_clamp_indirect=3
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.09
cam=D.cameras.new('Camera');s.camera=D.objects.new('Camera',cam);stage.objects.link(s.camera)
def render(key,pt,to,lens,w,h,samples,ortho=0):
 if key not in sys.argv and 'all' not in sys.argv:return
 test='test' in sys.argv
 s.camera.location=pt;v.look_at(s.camera,to);cam.lens=lens;cam.type='PERSP'
 if ortho:cam.type='ORTHO';cam.ortho_scale=ortho;s.camera.rotation_euler=(0,0,0)
 s.cycles.samples=4 if test else samples;s.cycles.use_adaptive_sampling=False
 s.render.resolution_x=w//2 if test else w;s.render.resolution_y=h//2 if test else h
 s.render.filepath=str(W/(key+('_test' if test else '')+'.png'))
 b.ops.render.render(write_still=True)
render('north',(-6.4,-6.25,11.3),(-.16,9.42,.88),42,2100,1260,32)
render('closer',(-7.65,4.25,4.95),(-2.20,11.06,.36),35,1920,1152,26)
render('plan',(0,0,34),(0,0,0),40,1500,3000,10,30)
