"""Only the standalone workstation is rendered. Lights and floor are in a separate preview collection."""
import bpy as b,sys,os
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1];D=b.data
b.ops.wm.open_mainfile(filepath=str(P/'ai_workstation.blend'),load_ui=True,use_scripts=False)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
c=D.collections.new('摄影棚  |  仅供渲染');s.collection.children.link(c)
world=D.worlds.new('Sky');world.use_nodes=True;s.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.61,.71,.9,1);bg.inputs[1].default_value=.42
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,at,size,sy,w,color):
 d=D.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=size;d.size_y=sy;d.energy=w;d.color=color
 o=D.objects.new(name,d);c.objects.link(o);o.location=loc;aim(o,at)
light('柔光',(-1.6,-1.7,2.9),(0,0,.65),1.8,1.6,97,(1,.92,.85))
light('右补光',(2.3,-.55,2.15),(0,0,.9),1.65,1.25,57,(.8,.9,1))
light('轮廓',(-.3,1.5,2.45),(0,0,.78),1.94,.9,118,(.69,.85,1))
light('仓内补光',(.03,-1.25,.47),(0,-.13,.38),.66,.52,6,(.86,.94,1))
light('正面',(.32,-2.2,1.15),(0,0,.7),1.4,1.3,25,(.95,.96,1))
b.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.00002))
o=b.context.object
for par in list(o.users_collection):par.objects.unlink(o)
c.objects.link(o)
m=D.materials.new('Studio  |  雾蓝灰');m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.135,.174,.218,1);bs.inputs['Roughness'].default_value=.49;o.data.materials.append(m)
# Curved studio sweep. Only rendered in previews.
import math
pts=[(2+2*math.sin(math.pi*k/64),2-2*math.cos(math.pi*k/64)) for k in range(33)]+[(4,12)]
mesh=D.meshes.new('无缝背景')
mesh.from_pydata([(x,y,z) for y,z in pts for x in (-10,10)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)])
for f in mesh.polygons:f.use_smooth=True
mesh.materials.append(m);o=D.objects.new('弧形背景',mesh);c.objects.link(o)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.sample_clamp_indirect=4
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.17
def camera(n,pt,to,lens):
 d=D.cameras.new(n);cam=D.objects.new(n,d);c.objects.link(cam)
 d.lens=lens;d.clip_start=.005;cam.location=pt;aim(cam,to);return cam
cams={
'pc':(camera('07  桌下主机仓', (.26,-1.52,.495),(0,-.145,.412),54),2160,1620),
'lens':(camera('06  视觉云台',(-.231,-.67,1.023),(-.563,.049,1.435),95),2160,1440),
'hero':(camera('01  全景',(-.72,-3.885,2.12),(-.023,-.155,.637),54),2400,1920),
'desk':(camera('02  台面',(.12,-2.6,1.935),(0,0,1.066),50),2520,1512),
'robot':(camera('03  执行端',(-1.19,-2.12,1.49),(-.385,.022,1.129),62),2100,1575),
'top':(camera('04  俯视',(0,-.207,3.3),(0,-.207,0),52),2400,1800),
'front':(camera('05  正面',(0,-3.93,1.45),(0,-.13,.68),55),2160,1800)}
cams['top'][0].data.type='ORTHO';cams['top'][0].data.ortho_scale=1.78;cams['top'][0].rotation_euler=(0,0,0)
s.camera=cams['hero'][0];s.render.resolution_x=2400;s.render.resolution_y=1920;s.cycles.samples=48
if '--save' in sys.argv:
 c.hide_viewport=True
 for o in c.objects:o.hide_select=True
 b.ops.object.select_all(action='DESELECT');b.context.view_layer.objects.active=None
 cl=next(c for c in D.collections if c.asset_data)
 with b.context.temp_override(id=cl):b.ops.ed.lib_id_load_custom_preview(filepath=str(P/'previews/hero.png'))
 b.ops.wm.save_as_mainfile(filepath=str(P/'ai_workstation.blend'),compress=True,relative_remap=False)
else:
 for n,(cam,w,h) in cams.items():
  if n not in sys.argv:continue
  test='test' in sys.argv
  s.camera=cam;s.cycles.samples=5 if test else 24;s.cycles.use_adaptive_sampling=not test;s.cycles.adaptive_threshold=.035
  s.render.resolution_x=w//2 if test else w;s.render.resolution_y=h//2 if test else h
  s.render.filepath=str(Path(os.environ['W'])/(n+'.png') if test else P/'previews'/(n+'.png'));b.ops.render.render(write_still=True)
