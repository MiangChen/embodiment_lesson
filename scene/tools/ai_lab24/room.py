import bpy as b,os,json,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector
F=Path(os.environ['F']);B=Path(os.environ['B']);L=Path(os.environ['L']);U=Path(os.environ['U'])
config=json.loads((F/'room.json').read_text());meta=json.loads((L/'tools/catalog.json').read_text())
D=b.data
b.ops.wm.open_mainfile(filepath=str(B/'exports/debug_center_north_5x4.blend'),load_ui=True,use_scripts=False)
b.context.preferences.filepaths.save_version=0
s=b.context.scene;s.name='机器人调试中心  |  48 席布置研究'
def old_scene():return {o.name:tuple(np.array(o.matrix_world).flatten()) for o in s.objects if o.type=='MESH'}
orig=old_scene();assert len(orig)==131
def library(k):
 path=U/'ai_workstation.blend' if k=='desk' else L/'models'/(k+'.blend')
 name='AI 工训桌  |  一桌两凳' if k=='desk' else meta[k]['title']
 with D.libraries.load(str(path),link=False) as (src,dst):
  assert name in src.collections;dst.collections=[name]
 a=dst.collections[0];a.use_fake_user=True;return a
def sub(name,parent,color='COLOR_05'):
 a=D.collections.new(name);parent.children.link(a);a.color_tag=color;return a
groups={};parts={}
for it in config['placements']:
 k=it['asset'];g=it['group'];name=it['name']
 if k not in parts:parts[k]=library(k)
 if g not in groups:groups[g]=sub(g,s.collection)
 parent=groups[g]
 if 'row' in it:
  subn='排 %02d'%(it['row']+1)
  if subn not in groups:groups[subn]=sub(subn,parent,'COLOR_04')
  parent=groups[subn]
  bank=subn+('  |  西侧三连桌' if it['xyz'][0]<0 else '  |  东侧三连桌')
  if bank not in groups:groups[bank]=sub(bank,parent,'COLOR_05')
  parent=groups[bank]
 ref=parts[k];o=D.objects.new(name,None);parent.objects.link(o)
 if 'select' in it:
  ref=ref.children[it['select']]
  # Source group has its own preview offset. Use a local wrapper collection.
  temp=D.collections.new(name+'  |  单件');temp.children.link(ref)
  temp.instance_offset=next(q for q in ref.objects if q.type=='EMPTY').location
  ref=temp
 o.instance_type='COLLECTION';o.instance_collection=ref;o.location=it['xyz'];o.rotation_euler.z=math.radians(it['yaw']);o.empty_display_size=.125
 o['组件']=k;o['位置 m']=it['xyz']
 if k=='desk':o['座位']=2
D.texts.new('01  布置说明').write('24 张双人工训桌采用同一资产的集合实例，共 4 排，每排 6 桌，左右各 3 桌并排相接，每组三连桌为 4.50 米。南侧为教学方向。\n选择各桌实例即可单独移动。全部桌椅共享源数据。48 席只检验空场静态设备的几何遮挡，未模拟人体。\n原有北侧场地及沙盘保持原位。')
s.camera=None
b.context.view_layer.update();assert old_scene()==orig
b.ops.object.select_all(action='DESELECT');b.context.view_layer.objects.active=None
for screen in D.screens:
 if screen.name not in ('Animation','Layout'):continue
 for area in screen.areas:
  if area.type!='VIEW_3D':continue
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True;sp.shading.shadow_intensity=.24
  v=sp.region_3d;v.view_perspective='ORTHO';v.view_location=(0,-.25,.65)
  if area.width<800:v.view_rotation=(1,0,0,0);v.view_distance=26
  else:v.view_rotation=Vector((.5,-.55,-.92)).to_track_quat('-Z','Y');v.view_distance=23
with b.context.temp_override(screen=D.screens['Layout']):
 b.ops.wm.save_as_mainfile(filepath=str(F/'room.blend'),compress=True,relative_remap=False)
b.ops.wm.open_mainfile(filepath=str(F/'room.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
assert old_scene()==orig and not D.libraries
assert all(i.packed_file for i in D.images if i.source=='FILE')
desks=[o for o in s.objects if o.get('组件')=='desk']
assert len(desks)==24 and len(set(o.instance_collection.name for o in desks))==1
assert sum(o.get('座位',0) for o in s.objects)==48
dg=b.context.evaluated_depsgraph_get()
hits={};T=Vector(config['target'])
for ob in desks:
 for pose in (-.375,.375):
  p=ob.matrix_world@Vector((pose,-.594,1.2))
  ray=T-p
  res=s.ray_cast(dg,p,ray.normalized(),distance=ray.length+.005)
  k=res[4].name if res[0] else 'outside';hits[k]=hits.get(k,0)+1
print('SIGHT',hits,flush=True);assert sum(q for k,q in hits.items() if '课件' in k)==config['1.2']['clear_centers']
assert all(abs(ob.rotation_euler.z-math.pi)<.0001 for ob in desks)
print('Validated complete room',len(s.objects),len(desks),len(D.libraries))
