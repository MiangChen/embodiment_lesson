"""Check asset in the saved Blender version and in the imported GLB."""
import bpy as b,struct,numpy as np,os,json,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
key=sys.argv[sys.argv.index('--')+1];m=P/'models'/key;r=P/'reports'/(key+'.json')
report=json.loads(r.read_text())
def check():
 root=b.data.objects['00  整体移动'];obs=[o for o in root.children_recursive if o.type=='MESH']
 assert report['meshes']==len(obs),(len(obs),report['meshes'])
 assert not b.data.libraries
 def bounds(obs):
  pts=[]
  for o in obs:
   if o.type!='MESH':continue
   v=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',v);T=np.array(o.matrix_world)
   pts.append(1000*(v.reshape(-1,3)@T[:3,:3].T+T[:3,3]))
  ar=np.vstack(pts);assert np.isfinite(ar).all()
  return np.array([ar.min(0),ar.max(0),np.ptp(ar,0)])
 assert np.allclose(bounds(obs),report['overall_bounds_mm'],atol=.01)
 assert len(root.children)==len(report['children'])
 for c in root.children:
  assert np.allclose(bounds(c.children_recursive),report['children'][c.name],atol=.02),c.name
 if key=='lectern':
  shell=next(o for o in obs if '台板  |' in o.name)
  assert np.allclose(bounds([shell])[1],[700,400,750],atol=.04)
  monitor=next(o for o in obs if o.name.startswith('图文  |  lesson'))
  norma=monitor.matrix_world.to_3x3()@monitor.data.polygons[0].normal
  assert abs(np.rad2deg(np.arccos(norma.z))-40)<.01
  assert abs(bounds([next(o for o in obs if '紧凑键盘' in o.name)])[0,2]-750)<.05
 if key=='board':
  screen=next(o for o in obs if '课件' in o.name)
  v=bounds([screen]);assert np.allclose(v[2],[1904,0,1071],atol=.01)
  assert np.linalg.norm(v[2])/25.4>=86
  for title in ['左翼','右翼']:assert abs(bounds([next(o for o in obs if title in o.name)])[0,1]-v[0,1])<.01
 return True
b.ops.wm.open_mainfile(filepath=str(m.with_suffix('.blend')),load_ui=False,use_scripts=False)
assert all(i.packed_file for i in b.data.images if i.source=='FILE')
assert any(c.asset_data and c.preview for c in b.data.collections)
report['blend_validated']=check()
raw=m.with_suffix('.glb').read_bytes()
magic,ver,n,jn,t=struct.unpack_from('<4sIII4s',raw)
assert magic==b'glTF' and ver==2 and n==len(raw) and t==b'JSON'
data=json.loads(raw[20:20+jn]);assert len(data['scenes'])==1 and len(data['scenes'][0]['nodes'])==1
assert not data.get('cameras') and all('bufferView' in i for i in data.get('images',[]))
assert not any('uri' in bb for bb in data['buffers'])
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(m.with_suffix('.glb')))
report['glb_validated']=check()
report['images_embedded']=len(data.get('images',[]))
report['sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [m.with_suffix('.blend'),m.with_suffix('.glb')]}
r.write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('VERIFIED',key,report['overall_bounds_mm'],report['meshes'],report['triangles'],flush=True)
