"""Add asset 20 to a copy of the debug center. Run with Blender 5.2 in background."""
import bpy as b, json, struct, hashlib, numpy as np
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1]; E=R/'exports';A=R/'assets/flexible_line';D=b.data
name='debug_center_north_5x4'
xyz=(-3.25,11.65,0.)
asset=next(m for m in json.loads((A/'manifest.json').read_text())['models'] if m['id']=='populated_sandbox_5x4')
def bounds(items):
 pts=[]
 for o,m in items:
  if o.type!='MESH':continue
  v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
  mat=np.array(m,dtype=np.float64);pts.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
 a=np.concatenate(pts)
 return np.stack((a.min(0),a.max(0))).round(6)
def sceneitems(objs):return [(o,o.matrix_world.copy()) for o in objs]
def signature(s):
 return {o.name:[list(np.array(o.matrix_world).flatten()),len(o.data.polygons),[m.name for m in o.data.materials]] for o in s.objects if o.type=='MESH'}
b.ops.wm.open_mainfile(filepath=str(E/'debug_center_with_assets.blend'),load_ui=True,use_scripts=False)
b.context.preferences.filepaths.save_version=0
s=b.context.scene;original=signature(s);assert len(original)==131
c=D.collections[asset['collection']]
assert c.asset_data and c not in list(s.collection.children)
group=D.collections.new('07  柔性产线  |  北侧宽边');group.color_tag='COLOR_05';s.collection.children.link(group)
inst=D.objects.new('实训沙盘  |  5 × 4 m  |  整体移动',None)
group.objects.link(inst);inst.instance_type='COLLECTION';inst.instance_collection=c;inst.location=xyz;inst.empty_display_size=.16
inst['asset_id']=asset['id'];inst['布置']='西北区，5 米边平行北侧幕墙，南向开放'
s.name='机器人调试中心  |  北侧柔性产线'
b.context.view_layer.update()
b.ops.object.select_all(action='DESELECT');b.context.view_layer.objects.active=inst
for screen in D.screens:
 if screen.name not in ('Animation','Layout'):continue
 for area in screen.areas:
  if area.type!='VIEW_3D':continue
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True;sp.shading.shadow_intensity=.28
  v=sp.region_3d;v.view_perspective='ORTHO'
  if area.width<800:
   v.view_location=(0,0,0);v.view_rotation=(1,0,0,0);v.view_distance=25
  else:
   v.view_location=(0,9.45,.84);v.view_rotation=Vector((.36,1,-.8)).to_track_quat('-Z','Y');v.view_distance=14.7
note=D.texts.get('00  柔性产线资产使用说明')
if note:
 note.clear();note.write('北侧柔性产线  /  15 × 30 m 调试中心\n\n集合 07 已放入 20 号完整实训沙盘，中心坐标 (-3.25, 11.65, 0) m。5 m 边平行北侧 15 m 幕墙，开口朝南。选中集合 07 下的实例可整组移动。\n保留原有台阶、R1、沙坑、Go2 和 Go2-W。资产浏览器的「当前文件」保留全部 22 个集合。\n')
with b.context.temp_override(screen=D.screens['Layout']):
 b.ops.wm.save_as_mainfile(filepath=str(E/(name+'.blend')),compress=True,relative_remap=False)
b.ops.wm.open_mainfile(filepath=str(E/(name+'.blend')),load_ui=True,use_scripts=False)
s=b.context.scene
assert signature(s)==original and len(s.objects)==132
assert not D.libraries and all(i.packed_file for i in D.images if i.source=='FILE')
assert len([c for c in D.collections if c.asset_data])==22
graph=b.context.evaluated_depsgraph_get()
parts=[(it.object.original,it.matrix_world.copy()) for it in graph.object_instances if it.is_instance and it.object.type=='MESH']
assert len(parts)==asset['mesh_objects']
box=bounds(parts)
assert np.allclose(box,[[-5.75,9.65,0],[-.75,13.65,.697]],atol=1e-6)
arch=D.collections['01_Architecture__15x30_shell']
north=bounds(sceneitems([o for o in arch.objects if o.name.startswith('north_')]))
slab=bounds(sceneitems([D.objects['floor_slab']]))
gaps={'north_frame':north[0,1]-box[1,1],'west_edge':box[0,0]-slab[0,0]}
assert abs(box[0,2]-slab[1,2])<1e-6
for col in s.collection.children:
 if col.name.startswith(('01_','07 ')):continue
 ob=bounds(sceneitems(col.objects));gap=np.maximum(0,np.maximum(ob[0,:2]-box[1,:2],box[0,:2]-ob[1,:2]))
 gaps[col.name]=np.linalg.norm(gap)
assert min(gaps.values())>1.2
print('PLACEMENT',box,north,slab,gaps,flush=True)
# Combine the two glTF buffers without re-encoding textures or changing material extensions.
def readglb(p):
 data=p.read_bytes()
 magic,ver,n,sz,t=struct.unpack_from('<4sIII4s',data)
 assert magic==b'glTF' and ver==2 and n==len(data) and t==b'JSON'
 j=json.loads(data[20:20+sz]);buf=data[28+sz:]
 assert len(j['buffers'])==1 and len(buf)==j['buffers'][0]['byteLength']
 return j,buf
base,left=readglb(E/'debug_center.glb');cell,right=readglb(A/asset['file'])
def shift(o,k,group):
 if k in o:o[k]+=len(base[group])
def tex(o):
 if isinstance(o,dict):
  for k,v in o.items():
   if k.endswith('Texture'):shift(v,'index','textures')
   else:tex(v)
for o in cell['bufferViews']:o['byteOffset']=o.get('byteOffset',0)+len(left)
for o in cell['accessors']+cell['images']:shift(o,'bufferView','bufferViews')
for o in cell['textures']:shift(o,'source','images');shift(o,'sampler','samplers')
for o in cell['materials']:tex(o)
for mesh in cell['meshes']:
 for prim in mesh['primitives']:
  for k in prim['attributes']:shift(prim['attributes'],k,'accessors')
  shift(prim,'indices','accessors');shift(prim,'material','materials')
for o in cell['nodes']:
 shift(o,'mesh','meshes')
 if 'children' in o:o['children']=[v+len(base['nodes']) for v in o['children']]
idx,=cell['scenes'][0]['nodes']
root=cell['nodes'][idx];assert 'matrix' not in root and 'translation' not in root
root['translation']=[xyz[0],xyz[2],-xyz[1]]
base['scenes'][0]['nodes'].append(idx+len(base['nodes']));base['scenes'][0]['name']=name
for k in ['nodes','meshes','images','samplers','materials','textures','accessors','bufferViews']:base[k].extend(cell[k])
base['extensionsUsed']=sorted(set(base['extensionsUsed']+cell['extensionsUsed']))
buf=left+right;base['buffers'][0]['byteLength']=len(buf)
meta=json.dumps(base,ensure_ascii=False,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
p=E/(name+'.glb');p.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
assert all('bufferView' in i for i in base['images'])
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(p))
s=b.context.scene;root=D.objects[root['name']]
items=[o for o in root.children_recursive if o.type=='MESH']
assert len(items)==asset['mesh_objects'] and np.allclose(box,bounds(sceneitems(items)),atol=1e-6)
assert len([o for o in s.objects if o.type=='MESH'])==len(items)+131
report={'asset':asset['id'],'location_m':xyz,'bounds_m':box.tolist(),'orientation':'open south, long side parallel to north glazing','horizontal_clearances_to_bounds_m':{k:round(float(v),5) for k,v in gaps.items()},'original_objects_unchanged':131,'asset_collections':22,'sandbox_mesh_instances':len(items),'glb_reimport_verified':True,'glb_images':len(base['images']),'sha256':{k:hashlib.sha256((E/(name+k)).read_bytes()).hexdigest() for k in ('.blend','.glb')}}
(E/(name+'_validation.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('VALID',report)
