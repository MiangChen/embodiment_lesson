import bpy as b,sys,os,json
from pathlib import Path
from mathutils import Vector
B=Path(os.environ['B']);F=Path(os.environ['F'])
sys.path.insert(0,str(B/'tools'));import render_v05 as v
D=b.data;b.ops.wm.open_mainfile(filepath=str(F/'room.blend'),load_ui=False,use_scripts=False)
s=b.context.scene;stage=D.collections.new('仅预览');s.collection.children.link(stage)
def wall(n,vs,col):
 me=D.meshes.new(n);me.from_pydata(vs,[],[(0,1,2,3)]);ma=D.materials.new(n);bs=ma.node_tree.nodes['Principled BSDF'];bs.inputs[0].default_value=col;bs.inputs['Roughness'].default_value=.71
 me.materials.append(ma);o=D.objects.new(n,me);stage.objects.link(o);return o
bg=D.worlds.new('World');s.world=bg;bg.use_nodes=True
bg.node_tree.nodes.get('Background').inputs[0].default_value=(.57,.68,.79,1);bg.node_tree.nodes.get('Background').inputs[1].default_value=.57
mat=(.57,.61,.64,1)
ty=-14.881 if not any(o.get('组件')=='teaching_wall' for o in s.objects) else -15.001
wall('南侧试挂背景',[(7.4,ty,0),(-7.5,ty,0),(-7.5,ty,4.5),(7.4,ty,4.5)],mat)
west=wall('西侧试景',[(-7.5,-15,0),(-7.5,15,0),(-7.5,15,4.5),(-7.5,-15,4.5)],(.48,.52,.57,1))
v.add_area(stage,'Key',(5.4,-4.4,8.75),(0,-6,.6),6,12,1360,(.96,.97,1))
v.add_area(stage,'Soft',(-3.7,-8,7.5),(0,-6,.46),6,9,885,(1,.90,.82))
v.add_area(stage,'Studio',(-1.7,7.74,7.7),(0,7,.7),7,7,1060,(.9,.95,1))
v.add_area(stage,'North',(1,-12,4),(0,-14.8,1.7),4,2,160,(1,.97,.92))
sun=D.lights.new('Sun','SUN');o=D.objects.new('Sun',sun);stage.objects.link(o);o.location=(12,8,17);v.look_at(o,(0,0,0));sun.energy=1.3;sun.angle=.126;sun.color=(1,.94,.82)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transmission_bounces=5;s.cycles.transparent_max_bounces=6;s.cycles.sample_clamp_indirect=4
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.04
cam=D.cameras.new('Camera');s.camera=D.objects.new('Camera',cam);stage.objects.link(s.camera);cam.clip_start=.01
def view(n,pos,at,lens,w,h,orth=False):
 if n not in sys.argv:return
 test='test' in sys.argv
 s.camera.location=pos;v.look_at(s.camera,at);cam.lens=lens;cam.type='PERSP'
 if orth:
  cam.type='ORTHO';cam.ortho_scale=lens
  if n=='deskplan':s.camera.rotation_euler=(0,0,3.14159265)
  elif n=='whole':s.camera.rotation_euler=(0,0,0)
 s.render.resolution_x=w//2 if test else w;s.render.resolution_y=h//2 if test else h
 s.cycles.samples=4 if test else 20;s.cycles.use_adaptive_sampling=not test;s.cycles.adaptive_threshold=.042
 s.render.filepath=str(F/(n+('_test' if test else '')+'.png'));b.ops.render.render(write_still=True)
view('hall',(0,5.98,10.5),(0,-7.63,.48),32.5,2832,1940)
view('rear',(0,2.84,2.87),(0,-9.5,.96),27,2592,1560)
view('deskplan',(0,-8.03,23),(0,-8.03,0),16.48,2430,2270,True)
view('whole',(0,0,35),(0,0,0),31.0,1660,3220,True)
view('perspective',(-5.16,.96,4.16),(.29,-9.1,.84),29,2640,1650)
