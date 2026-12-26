import bpy as b,bmesh,numpy as np,json,sys,math,os
from math import pi,cos,sin,radians
from mathutils import Vector,Matrix,Euler
from pathlib import Path
key=sys.argv[sys.argv.index('--')+1]
args=sys.argv[sys.argv.index('--')+2:]
P=Path(__file__).resolve().parents[1];R=P.parent.parent
W=Path(os.environ.get('F',P/'build'));W.mkdir(parents=True,exist_ok=True)
def run(n):exec(compile((P/'tools'/(n+'.py')).read_text(),n+'.py','exec'),globals())
info=json.loads((P/'tools'/'catalog.json').read_text())[key]
title=info['title'];mode='final' if 'final' in args else 'test'
D=b.data;b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name=title;s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS'
b.context.preferences.filepaths.save_version=0
def col(parent,name,color=5):
 c=D.collections.new(name);parent.children.link(c);c.color_tag='COLOR_0'+str(color);return c
master=col(s.collection,title,5)
def obj(name,c,data=None,par=None,loc=(0,0,0)):
 o=D.objects.new(name,data);c.objects.link(o);o.parent=par;o.location=Vector(loc)*.001
 if not data:o.empty_display_size=.028
 return o
root=obj('00  整体移动',master)
M={}
def mat(n,h,metal=.0,rough=.38,e=0):
 rgba=tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
 m=D.materials.new(n);M[n]=m;m.diffuse_color=rgba;m.metallic=metal;m.roughness=rough
 p=m.node_tree.nodes.get('Principled BSDF').inputs;p[0].default_value=rgba;p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if e:p['Emission Color'].default_value=rgba;p['Emission Strength'].default_value=e
for a in [('Ivory','f4f5f1',.03,.25),('Porcelain','e8edef',.21,.33),('Pearl','f9fbfe',.15,.31),('Ash','bdc9d3',.24,.34),('Al','b5bfc8',.78,.29),('Chrome','d2d9e0',.91,.21),('Steel','63788a',.73,.34),('Ink','193045',.31,.32),('Graphite','263342',.29,.37),('Rubber','151f29',.0,.61),('Carbon','080e16',.08,.32),('Glass','071d34',.45,.12),('Glare','205185',.48,.15),('Coral','af1830',.18,.34),('Red','e93328',.12,.26),('Sky','2369da',.1,.31),('PCB','147662',.17,.44),('PCB2','224e78',.17,.42),('Jade','00a58b',.14,.31),('Gold','dda83b',.6,.28),('Caution','ffb924',.12,.34),('WhiteLED','b1e4ff',0,.22,.26),('MintLED','25ffc3',0,.19,2.3),('OrangeLED','ff8331',0,.2,2.0),('BlueLED','3fbcff',0,.18,1.9),('Stop','ff1744',0,.24,1.8),('Mat','425461',0,.78)]:mat(*a)
def group(name,loc=(0,0,0),color=5):
 global C,G
 C=col(master,name,color);G=obj(name,C,None,root,loc);return G
# Buffer primitives into one editable mesh per removable part. Keep rounded edges.
cache={}
def shape(dim,r,segments=3):
 key=(tuple(dim),r,segments)
 if key in cache:return cache[key]
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:v.co=Vector([a*b for a,b in zip(v.co,dim)])
 if r>0:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(r,min(dim)*.48),segments=segments,profile=.5,affect='EDGES')
 bm.verts.index_update();bm.normal_update()
 vs=[tuple(v.co) for v in bm.verts];fs=[[v.index for v in f.verts] for f in bm.faces];bm.free();cache[key]=(vs,fs);return vs,fs
def rot(r):
 if isinstance(r,Matrix):return r
 return Euler(tuple(radians(i) for i in r),'XYZ').to_matrix()
def box(m,p,d,r=0,a=(0,0,0)):
 vs,fs=shape(d,r);push(m,p,vs,fs,a)
def push(m,p,vs,fs,a):
 i=len(V);R=rot(a);pt=Vector(p);V.extend([tuple((pt+R@Vector(v))*.001) for v in vs]);F.extend([tuple(k+i for k in f) for f in fs]);K.extend([m]*len(fs))
def cyl(m,p,r,h,a=(0,0,0),n=32,r2=None):
 if r2==None:r2=r
 vs=[(rad*cos(2*pi*i/n),rad*sin(2*pi*i/n),z) for z,rad in [(-h/2,r),(h/2,r2)] for i in range(n)]
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 push(m,p,vs,fs,a)
front=(90,0,0);side=(0,90,0)
def beam(m,p,q,w,h=None,r=0):
 u=Vector(p);v=Vector(q);R=(v-u).to_track_quat('Z','Y').to_matrix()
 if h:box(m,(v+u)*.5,(w,h,(v-u).length),r,R)
 else:cyl(m,(v+u)*.5,w,(v-u).length,R,20)
def reset():
 global V,F,K
 V=[];F=[];K=[]
reset()
def finish(name,pivot=(0,0,0),parent=None):
 me=D.meshes.new(name);off=Vector(pivot)*.001
 me.from_pydata([Vector(v)-off for v in V],[],F)
 keys=list(dict.fromkeys(K))
 for k in keys:me.materials.append(M[k])
 inds={k:i for i,k in enumerate(keys)};me.polygons.foreach_set('material_index',np.array([inds[k] for k in K],dtype=np.int32));me.update()
 o=obj(name,C,me,parent or G,pivot);reset();return o
def plate(n,x,y,z,w,h,parent=None,top=False,e=0):
 if n not in M:
  mat(n,'ffffff',0,.35);m=M[n];nt=m.node_tree;p=nt.nodes.get('Principled BSDF');tx=nt.nodes.new('ShaderNodeTexImage')
  im=D.images.load(str(P/'materials'/(n+'.png')));im.pack();im.filepath_raw='//materials/'+n+'.png';tx.image=im
  nt.links.new(tx.outputs[0],p.inputs['Base Color'])
  if e:nt.links.new(tx.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=e
 me=D.meshes.new('Print '+n);verts=[(i*w/2000,j*h/2000 if top else 0,0 if top else j*h/2000) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 me.from_pydata(verts,[],[(0,1,2,3)]);me.materials.append(M[n]);uv=me.uv_layers.new()
 for l,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[l].uv=v
 return obj('图文  |  '+n,C,me,parent or G,(x,y,z))
def screw(x,y,z,r=3):
 cyl('Chrome',(x,y,z),r,1.2,n=12);cyl('Graphite',(x,y,z+.63),r*.48,.3,n=6)
def ac(x,y,z,k=1):
 box('Pearl',(x,y,z),(45*k,4,44*k),2)
 for i in [-1,1]:
  box('Carbon',(x+i*7*k,y-2.15,z+8*k),(2.6*k,.6,7*k),.22)
  box('Carbon',(x+i*8*k,y-2.15,z-10*k),(3*k,.6,8*k),.18,(0,i*31,0))
 box('Carbon',(x,y-2.15,z-2*k),(3*k,.6,7*k),.2)
def rj45(x,y,z):
 box('Al',(x,y,z),(16,7,14),.62);box('Carbon',(x,y-3.65,z),(13,.5,9),.12);box('Carbon',(x,y-3.7,z-4),(6,.52,4))
 for t in range(8):box('Gold',(x-4.2+t*1.2,y-4,z+2.65),(.58,.32,2))
 for i in [-1,1]:box('MintLED' if i<0 else 'OrangeLED',(x+i*5.8,y-3.66,z+5.65),(2,.33,1.2))
def bounds(obs):
 ar=[]
 for o in obs:
  if o.type!='MESH':continue
  a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);T=np.array(o.matrix_world);ar.append(a.reshape(-1,3)@T[:3,:3].T+T[:3,3])
 v=np.vstack(ar);return np.round(np.array([v.min(0),v.max(0),np.ptp(v,0)]).astype(float)*1000,3).tolist()
def panel(m,p,w,h,d,r=14,axis='front',steps=10):
 # extruded rounded face with a flat top. Radius is independent of skin thickness.
 ring=[]
 for i in range(4):
  for j in range(steps+1):
   a=pi*.5*(i+j/steps)
   ring.append(((w/2-r)*(1 if i in [0,3] else -1)+r*cos(a),(h/2-r)*(1 if i<2 else -1)+r*sin(a)))
 nn=len(ring);vs=[(u,v,z) for z in (-d/2,d/2) for u,v in ring]
 fs=[tuple(reversed(range(nn))),tuple(range(nn,2*nn))]+[(i,(i+1)%nn,(i+1)%nn+nn,i+nn) for i in range(nn)]
 push(m,p,vs,fs,front if axis=='front' else ((0,90,0) if axis=='side' else (0,0,0)))
def bolts(x,y,z,r=3,m='Al',f=front):
 cyl(m,(x,y,z),r,1,f,24);cyl('Rubber',Vector((x,y,z))+rot(f)@Vector((0,0,.5)),r*.56,.36,f,6)
def inspect_model():
 b.context.view_layer.update()
 stack=list(root.children_recursive);parts=[o for o in stack if o.type=='MESH']
 assert all(o.data.polygons and len(o.data.materials)>0 for o in parts)
 assert len(root.children)==len(master.children)
 dims=bounds(parts)
 print('Measured',dims,flush=True)
 assert np.allclose(dims[2],info['dimensions'],atol=.1),dims
 assert abs(dims[0][2])<.01
 return dict(title=title,overall_bounds_mm=dims,children={c.name:bounds(c.all_objects) for c in master.children},meshes=len(parts),triangles=sum(len(o.data.loops)-2*len(o.data.polygons) for o in parts))
def emboss(txt,name,x,y,z,width,depth,material,spacing=1.15,font_file='Hiragino Sans GB.ttc'):
 cu=D.curves.new(name,type='FONT');cu.body=txt;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=5
 cu.font=D.fonts.load('/System/Library/Fonts/'+font_file,check_existing=True);cu.space_character=spacing
 ob=obj(name,C,cu,G,(x,y,z));ob.rotation_euler.x=pi/2
 b.context.view_layer.update()
 fac=width*.001/ob.dimensions.x;ob.scale=(fac,fac,fac)
 cu.extrude=depth*.0005/fac;cu.bevel_depth=.00048/fac;cu.bevel_resolution=1;cu.materials.append(M[material])
 b.ops.object.select_all(action='DESELECT');ob.select_set(True);b.context.view_layer.objects.active=ob
 b.ops.object.convert(target='MESH');b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return ob
mat('Charcoal','1d252d',.26,.31);mat('Cobalt','143d67',.22,.31);mat('Frame','7b858f',.72,.26)
mat('Stone','c8d2d6',.08,.43);mat('Night','0d1318',.12,.27);mat('Teal','198f89',.29,.31)
mat('Flame','ff7c34',.16,.3);mat('Slate','334353',.18,.35);mat('Alloy','d2d6d8',.61,.28)
stage='ground';zoom=1.;shot={};custom={}
run(key)
assert len(V)==0
report=inspect_model()
report['checks']=custom
b.ops.object.select_all(action='DESELECT');b.context.view_layer.objects.active=None
D.orphans_purge(do_recursive=True)
master.asset_mark();master.use_fake_user=True;master.asset_data.description=info['description']
root['类别']=title;root['说明']=info['description']
model=P/'models'/key
if mode=='final':
 b.ops.export_scene.gltf(filepath=str(model.with_suffix('.glb')),export_format='GLB',export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=True)
run('studio')
if mode=='final':
 (P/'reports'/(key+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
