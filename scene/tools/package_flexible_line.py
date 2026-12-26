"""Add collection thumbnails and embed an independent copy of the library into the v0.5 scene."""
import bpy as b, json, math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
A=R/'assets/flexible_line';W=R/'build/flexible_line';D=b.data
models=json.loads((W/'models.json').read_text())
def opened(path):
 b.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
 b.context.preferences.filepaths.save_version=0
def saved(path):
 with b.context.temp_override(screen=D.screens['Animation']):
  b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
def thumbnails():
 for m in models:
  c=D.collections[m['collection']]
  if not c.asset_data:c.asset_mark()
  c.use_fake_user=True
  c.asset_data.description=m['display_name']+'  /  '+m['id']+'  /  '+ ' × '.join(str(round(x*1000,1)).removesuffix('.0') for x in m['blender_extents_m'])+' mm'
  with b.context.temp_override(id=c):
   assert 'FINISHED' in b.ops.ed.lib_id_load_custom_preview(filepath=str(A/m['preview']))
  assert c.preview.image_size[0]>0
def layout(center):
 anim=D.screens['Animation']
 D.workspaces['Animation'].name='柔性产线'
 for area in anim.areas:
  if area.type=='DOPESHEET_EDITOR':
   with b.context.temp_override(screen=anim,area=area):
    area.type='FILE_BROWSER';area.ui_type='ASSETS';sp=area.spaces.active
   sp.show_region_toolbar=True;sp.show_region_ui=False
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
   v=sp.region_3d;v.view_perspective='ORTHO'
   if area.width<800:
    v.view_rotation=(1,0,0,0);v.view_location=(0,0,0);v.view_distance=26 if center else 3.
   else:
    v.view_rotation=Vector((.45,1,-.73)).to_track_quat('-Z','Y')
    v.view_location=(0,7.8,.25) if center else (0,0,.25)
    v.view_distance=16.5 if center else 2.85

opened(W/'library.blend')
thumbnails()
layout(False)
saved(A/'flexible_line.blend')
opened(R/'exports/debug_center.blend')
s=b.context.scene
with D.libraries.load(str(A/'flexible_line.blend'),link=False) as (src,dst):
 dst.collections=[m['collection'] for m in models]
thumbnails()
layout(True)
assert len(s.objects)==131 and len(s.collection.children)==6 and len(D.scenes)==1
for ar in D.screens['Layout'].areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
  v=sp.region_3d;v.view_perspective='ORTHO';v.view_rotation=Vector((.65,1,-.72)).to_track_quat('-Z','Y');v.view_location=(0,5.4,.65);v.view_distance=20
t=D.texts.new('00  柔性产线资产使用说明');t.use_fake_user=True
t.write('当前场景沿用机器人调试中心 v0.5。柔性产线模型作为集合资产内嵌，未摆入场地。\n切换到顶部“柔性产线”工作区，在下方资产浏览器选择“当前文件”，拖放所需集合。\n01 含屏墙及控制台，02 仅含实训沙盘和设备，03 是空沙盘。单件放上空沙盘时底面相对地面为 0.0975 m。\n资产沿用原项目的静态模型，单位为米。要修改内部零部件，可先将集合实例转为真实对象。\n')
saved(R/'exports/debug_center_with_assets.blend')
