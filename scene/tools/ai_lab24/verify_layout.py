import json,os,hashlib,struct,math
from pathlib import Path
F=Path(os.environ["F"]);B=Path(os.environ["B"]);data=json.loads((F/'room-ok.json').read_text())
def read_meta(p):
 with p.open('rb') as f:
  magic,ver,n,sz,t=struct.unpack('<4sIII4s',f.read(20));assert magic==b'glTF' and ver==2 and t==b'JSON' and n==p.stat().st_size
  j=json.loads(f.read(sz))
 return j
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scene=read_meta(F/'room.glb');orig=read_meta(B/'exports/debug_center_north_5x4.glb')
for group in ['meshes','materials','images','nodes','bufferViews','accessors','textures','samplers']:
 assert scene[group][:len(orig[group])]==orig[group]
assert all(h(F/('room.'+k))==v for k,v in data['checksums'].items())
assert len(scene['scenes'][0]['nodes'])==len(orig['scenes'][0]['nodes'])+len(data['placements'])
nodes=scene['nodes'];roots=[nodes[k] for k in scene['scenes'][0]['nodes']]
desks=[o for o in roots if o['name'].startswith('工训桌 ')]
assert len(desks)==24
def all_desc(obj):
 for cid in obj.get('children',[]):
  c=nodes[cid];yield c;yield from all_desc(c)
for i,desk in enumerate(desks):
 sub=list(all_desc(desk));names=[n.get('name','') for n in sub if 'mesh' in n]
 assert sum(1 for name in names if '左凳' in name)==sum(1 for name in names if '右凳' in name)==1
 assert sum(1 for name in names if 'RTX 5060' in name or '5060' in name) or any('5060' in n['name'] for n in sub)
 assert all(abs(a-b)<1e-5 for a,b in zip(desk['rotation'],[0,1,0,0]))
 x,y,z=desk['translation'];assert abs(y)<1.e-6
 assert abs(x-[-4.8,-3.3,-1.8,1.8,3.3,4.8][i%6])<1.e-6 and abs(z-(10.8-2.6*(i//6)))<1.e-6
print('Pass: 4 rows, 8 groups, 24 desks, 48 seats, same direction and intact source GLB.')
