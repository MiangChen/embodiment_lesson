"""Blender validation of the independent library and scene with local collections."""
import bpy as b, numpy as np, hashlib, json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
A=R/'assets/flexible_line';W=R/'build/flexible_line';D=b.data
models=json.loads((W/'models.json').read_text())
def read(path):
 b.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
 return b.context.scene
def geom(o):
 v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
 return [o.name,tuple(o.matrix_world),len(o.data.polygons),hashlib.sha256(v.tobytes()).hexdigest(),tuple(m.name for m in o.data.materials)]
def signature(s):
 return {o.name:str(geom(o)) for o in s.objects}
def scene_info(s):
 return sorted([(c.name,sorted(o.name for o in c.objects)) for c in s.collection.children])
original=read(R/'exports/debug_center.blend');base=signature(original);layout=scene_info(original)
checks={}
for path in (A/'flexible_line.blend',R/'exports/debug_center_with_assets.blend'):
 s=read(path)
 print('OPEN',path,b.context.window.workspace.name,len(s.objects),len(D.libraries),flush=True)
 assert len(D.scenes)==1 and not D.libraries
 assert len([c for c in D.collections if c.asset_data])==len(models)
 assert all(i.packed_file for i in D.images if i.source=='FILE')
 assert b.context.window.workspace.name=='柔性产线'
 assert any(a.ui_type=='ASSETS' for a in b.context.screen.areas)
 for m in models:
  c=D.collections[m['collection']]
  assert c.asset_data and c.preview and c.preview.image_size[0]>0,c.name
  assert len([o for o in c.objects if o.type=='MESH'])==m['mesh_objects']
  assert all(o.type in {'EMPTY','MESH'} for o in c.all_objects)
  assert len([o for o in c.objects if o.parent==None])==1
  assert not any(o.parent and o.parent.name not in c.objects for o in c.objects)
 checks[path.name]=dict(assets=len(models),packed_images=len(D.images),objects_in_scene=len(s.objects),independent=True,previews=len(models),workspace=b.context.window.workspace.name)
 if path.parent.name=='exports':
  assert base==signature(s) and layout==scene_info(s)
  checks['scene_geometry_transforms_material_slots_and_groups_match']=True
  assert len(s.objects)==131
  for m in models:
   c=D.collections[m['collection']]
   assert c not in list(s.collection.children)
   temp=b.data.objects.new('TEST',None);temp.instance_type='COLLECTION';temp.instance_collection=c
   s.collection.objects.link(temp);b.context.view_layer.update()
   graph=b.context.evaluated_depsgraph_get()
   count=sum(1 for i in graph.object_instances if i.is_instance and i.object.type=='MESH')
   assert count==m['mesh_objects'],(m['id'],count,m['mesh_objects'])
   b.data.objects.remove(temp,do_unlink=True)
  checks['instances_tested_in_memory']=len(models)
(W/'library_check.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
print(checks)
