"""Run in Blender 5.2 background with factory settings. Builds library, never alters the center scene."""
import bpy as b, math, json, sys, os
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from math import radians
R=Path(__file__).resolve().parents[1]
A=R/'assets/flexible_line'
W=R/'build/flexible_line'
W.mkdir(exist_ok=True,parents=True)
D=b.data
b.ops.wm.open_mainfile(filepath=str(A/'source/柔性产线实训沙盘.blend'),load_ui=False,use_scripts=False)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.name='柔性产线 · 资产库'
roots={int(o.name[:2]):o for o in s.objects if o.type=='EMPTY' and o.parent is None}
members=lambda obj: [obj]+[q for q in obj.children_recursive if not q.hide_render]
parts={i:members(o) for i,o in roots.items()}
wall=[o for o in parts[8] if o.name.split('_')[0] in ('Wall','Join','Fin','Panel','Glow')]
desk=[o for o in parts[8] if o not in wall and o.name!='Floor_1613']
platform=sum([parts[i] for i in range(1,8)],[])
full=platform+desk+wall
assert len([o for o in full if o.type=='MESH'])==1696
spec=[]
def add(cat,key,title,typ,obs,origin=(0,0),yaw=0):
 spec.append((cat,key,title,typ,obs,origin,yaw))
def sub(n):return members(D.objects[n])
def rootpos(n):return D.objects[n].matrix_world.translation.xy
add('assemblies','flexible_line','产线总成','总成',full)
add('assemblies','populated_sandbox','实训沙盘总成','总成',platform)
add('platforms','training_sandbox','空沙盘与围板','沙盘',parts[7])
for i,key,title in [(1,'mobile_manipulator','移动操作机器人'),(2,'material_carrier','物料搬运车')]:
 add('robots',key,title,'移动机器人',parts[i],roots[i].location.xy,roots[i].matrix_world.to_euler().z)
for i,key,title in [(3,'dual_arm_cell','双机械臂作业台'),(4,'vision_inspection','视觉检测线'),(5,'raw_materials','原料工位'),(6,'finished_goods','成品工位')]:
 add('stations',key,title,'工位',parts[i],roots[i].location.xy)
add('stations','teaching_console','教学控制台','工位',desk,(0,1.64))
add('fixtures','display_wall','展示背景墙','配套',wall,(0,2.27))
for i,key,title in [('车载机械臂','mobile_arm','车载机械臂'),('取件臂','pick_arm','取件机械臂'),('放置臂','place_arm','放置机械臂')]:
 add('arms',key,title,'机械臂',sub(i),rootpos(i))
for i,key,title in [('Body01','chassis_01','移动操作底盘'),('Body02','chassis_02','物料搬运底盘'),('LiftModule','lift_module','载物升降组件'),('双目视觉','stereo_vision','双目视觉组件'),('作业台','workbench','作业台底座')]:
 add('components',key,title,'组件',sub(i),rootpos(i),D.objects[i].matrix_world.to_euler().z)
for c in list(s.collection.children):s.collection.children.unlink(c)
s.camera=None
b.context.view_layer.update()
models=[]
def extent(obs):
 pts=[]
 for o in obs:
  if o.type!='MESH':continue
  a=np.empty(len(o.data.vertices)*3,np.float32)
  o.data.vertices.foreach_get('co',a)
  mx=np.array(o.matrix_world)
  pts.append(a.reshape(-1,3)@mx[:3,:3].T+mx[:3,3])
 pts=np.vstack(pts)
 return Vector(pts.min(0)),Vector(pts.max(0))
def nums(v):return [round(n,7) for n in v]
def emit(ix,cat,key,title,typ,obs,origin,yaw):
 prefix=f'{ix:02d}  {title}'
 c=D.collections.new(prefix);s.collection.children.link(c)
 c.asset_mark();c.asset_data.description=f'{title} / {key} · 米制 · 柔性产线'
 for t in ['柔性产线',typ,key]:c.asset_data.tags.new(t)
 c.use_fake_user=True
 pivot=Vector((*origin,extent(platform if key=="flexible_line" else obs)[0].z))
 tf=Matrix.Rotation(-yaw,4,'Z')@Matrix.Translation(-pivot)
 r=D.objects.new('FL  |  '+key,None);c.objects.link(r);r.empty_display_size=.048
 r['asset_id']=key
 dup={o:o.copy() for o in obs}
 for o,q in dup.items():
  c.objects.link(q)
  if o.parent in dup:q.parent=dup[o.parent]
  else:q.parent=r;q.matrix_parent_inverse=Matrix.Identity(4);q.matrix_basis=tf@o.matrix_world
  if key=='flexible_line':
   # Match the display wall and console bases to the sandbox bottom.
   if o==roots[8]:q.location.z-=.0105
   if o in wall:q.location.z+=.033
 b.context.view_layer.update()
 lo,hi=extent(c.objects)
 assert abs(lo.z)<.00001,(key,lo)
 p=A/cat/(key+'.glb');p.parent.mkdir(exist_ok=True,parents=True)
 record=dict(id=key,category=typ,display_name=title,collection=c.name,file=str(p.relative_to(A)),preview=f'previews/{key}.png',pivot_in_source_m=nums(pivot),yaw_in_source_deg=round(math.degrees(yaw),5),blender_bounds_m=[nums(lo),nums(hi)],blender_extents_m=nums(hi-lo),mesh_objects=sum(1 for o in c.objects if o.type=='MESH'))
 models.append(record)
 print('EXPORT',record,flush=True)
 if '--library-only' not in sys.argv:
  for o in c.objects:o.select_set(True)
  op=b.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_yup=True,use_selection=True,export_lights=False,export_cameras=False,export_animations=False,export_materials='EXPORT',export_extras=False,export_image_format='AUTO')
  assert 'FINISHED' in op
 s.collection.children.unlink(c)
 b.context.view_layer.update()
 return c
# GLB supports scalar alpha for the tinted safety shield. Keep the native shader in the blend.
ac=D.materials['Acrylic'];nt=ac.node_tree;out=nt.nodes.get('Material Output');bs=nt.nodes.get('Principled BSDF')
nt.links.new(bs.outputs[0],out.inputs['Surface']);bs.inputs['Alpha'].default_value=.17
libs=[emit(i,*q) for i,q in enumerate(spec,1)]
nt.links.new(nt.nodes.get('Mix Shader').outputs[0],out.inputs['Surface']);bs.inputs['Alpha'].default_value=1.
(W/'models.json').write_text(json.dumps(models,ensure_ascii=False,indent=2))
s.collection.children.link(libs[1])
b.context.view_layer.update()
D.orphans_purge(do_recursive=True)
for im in D.images:
 if im.source=='FILE':
  assert im.packed_file
  im.filepath_raw='//textures/'+im.name
for screen in D.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
   v=sp.region_3d;v.view_perspective='ORTHO';v.view_distance=2.95;v.view_location=(0,0,.23);v.view_rotation=Vector((-.23,1,-.68)).to_track_quat('-Z','Y')
s.render.filepath='//';s.unit_settings.length_unit='METERS'
b.ops.object.select_all(action='DESELECT')
b.ops.wm.save_as_mainfile(filepath=str(W/'library.blend'),compress=True,relative_remap=False)
