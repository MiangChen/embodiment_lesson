import bpy as b,os,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
F=Path(os.environ['F']);D=b.data
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(F/'room.glb'))
s=b.context.scene;dg=b.context.evaluated_depsgraph_get()
data=json.loads((F/'room.json').read_text())
for it in data['placements']:
 o=D.objects[it['name']];assert (o.matrix_world.translation-Vector(it['xyz'])).length<1e-4
 v=o.matrix_world.to_quaternion()@Vector((0,1,0));a=math.radians(it['yaw'])
 assert (v-Vector((-math.sin(a),math.cos(a),0))).length<1e-4
to=Vector(data['target']);passed=0;found=set()
for i,it in enumerate(data['placements'][:24]):
 o=D.objects[it['name']];assert sum(x.type=='MESH' for x in o.children_recursive)==55
 found.add(next(x for x in o.children_recursive if '左凳' in x.name).data)
 for x in [-.375,.375]:
  p=o.matrix_world@Vector((x,-.594,1.2));v=to-p
  res=s.ray_cast(dg,p,v.normalized(),distance=v.length+.005)
  if res[0] and '课件' in res[4].name:passed+=1
print('GLB PASS',passed,len(found),flush=True);assert passed==data['1.2']['clear_centers'] and len(found)==1
assert all(it['yaw']==180 for it in data['placements'][:24])
data['validated_glb_centers']=passed
data['checksums']={name:hashlib.sha256((F/('room.'+name)).read_bytes()).hexdigest() for name in ['blend','glb']}
(F/'room-ok.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
