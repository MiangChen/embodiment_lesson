import copy,json,os,struct,math
from pathlib import Path
F=Path(os.environ['F']);B=Path(os.environ['B']);L=Path(os.environ['L']);U=Path(os.environ['U'])
config=json.loads((F/'room.json').read_text())
def glb(p):
 raw=p.read_bytes();magic,ver,n,sz,t=struct.unpack_from('<4sIII4s',raw)
 assert magic==b'glTF' and ver==2 and n==len(raw) and t==b'JSON'
 j=json.loads(raw[20:20+sz]);buf=raw[28+sz:];assert len(j['buffers'])==1
 assert j['buffers'][0]['byteLength']<=len(buf) and len(buf)%4==0
 assert not j.get('animations') and not j.get('skins')
 return j,buf
base,data=glb(B/'exports'/'debug_center_north_5x4.glb')
buf=bytearray(data);roots=base['scenes'][0]['nodes'];base['scenes'][0]['name']='机器人调试中心  |  24 桌 48 席'
def shift(o,k,group):
 if k in o:o[k]+=len(base.get(group,[]))
def tex(o):
 if isinstance(o,dict):
  for k,v in o.items():
   if k.endswith('Texture'):shift(v,'index','textures')
   else:tex(v)
def read(key):
 p=U/'ai_workstation.glb' if key=='desk' else L/'models'/(key+'.glb')
 j,b=glb(p)
 for o in j['bufferViews']:o['byteOffset']=o.get('byteOffset',0)+len(buf)
 for o in j['accessors']+j.get('images',[]):shift(o,'bufferView','bufferViews')
 for o in j.get('textures',[]):shift(o,'source','images');shift(o,'sampler','samplers')
 for o in j['materials']:tex(o)
 for mesh in j['meshes']:
  for prim in mesh['primitives']:
   for k in prim['attributes']:shift(prim['attributes'],k,'accessors')
   shift(prim,'indices','accessors');shift(prim,'material','materials')
 for o in j['nodes']:shift(o,'mesh','meshes')
 for k in ['meshes','images','samplers','materials','textures','accessors','bufferViews']:
  if j.get(k):base.setdefault(k,[]).extend(j[k])
 for k in ['extensionsUsed','extensionsRequired']:
  if j.get(k):base[k]=sorted(set(base.get(k,[])+j[k]))
 buf.extend(b)
 return j
lib={}
for it in config['placements']:
 key=it['asset']
 if key not in lib:lib[key]=read(key)
 cur=lib[key];idx,=cur['scenes'][0]['nodes']
 if 'select' in it:idx=cur['nodes'][idx]['children'][it['select']]
 def clone(idx):
  copy0=copy.deepcopy(cur['nodes'][idx]);n=len(base['nodes']);base['nodes'].append(copy0)
  if 'children' in copy0:copy0['children']=[clone(c) for c in copy0['children']]
  return n
 new=clone(idx);node=base['nodes'][new];node['name']=it['name']
 assert 'matrix' not in node and not node.get('rotation')
 x,y,z=it['xyz'];a=math.radians(it['yaw'])*.5;node['translation']=[x,z,-y];node['rotation']=[0,math.sin(a),0,math.cos(a)]
 roots.append(new)
base['buffers'][0]['byteLength']=len(buf);meta=json.dumps(base,ensure_ascii=False,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
(F/'room.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
assert all('bufferView' in im for im in base['images'])
print('new GLB',len(buf),len(base['nodes']),len(base['meshes']))
