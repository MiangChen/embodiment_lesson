"""Blender 5.2. Add 5 m x 4 m variants to both local asset files. Run after package_flexible_line.py."""
import bpy as b,numpy as np,math,json,sys
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi
R=Path(__file__).resolve().parents[1];A=R/'assets/flexible_line';W=R/'build/flexible_line'
D=b.data
meta=json.loads((W/'models.json').read_text())[:19]
def bounds(objects):
 p=[]
 for o in objects:
  if o.type!='MESH':continue
  a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
  M=np.array(o.matrix_world);p.append(a.reshape(-1,3)@M[:3,:3].T+M[:3,3])
 v=np.vstack(p);return v.min(0),v.max(0)
def duplicate(c,src,par=None):
 q=src.copy();c.objects.link(q);q.parent=par;return q
def fresh(c,name,par=None,mesh=None):
 q=D.objects.new(name,mesh);c.objects.link(q);q.parent=par
 if not mesh:q.empty_display_size=.08
 return q
def rename_mesh(o,name):
 o.data=o.data.copy();o.data.name=name
def stretch(o,axis,delta):
 # Preserve fillets and profile at the ends.
 for v in o.data.vertices:
  v.co[axis]+=math.copysign(1.,v.co[axis])*delta/2
 o.data.update()
def geom(c,par,name,mat,quads):
 pts=[];faces=[]
 for quad in quads:
  k=len(pts);pts.extend(quad);faces.append(tuple(range(k,k+len(quad))))
 me=D.meshes.new(name);me.from_pydata(pts,[],faces);me.materials.append(D.materials[mat]);me.update()
 return fresh(c,name,par,me)
def rect(x,y,w,h,z,theta=0):
 return [(x+i*w*cos(theta)/2-j*h*sin(theta)/2,y+i*w*sin(theta)/2+j*h*cos(theta)/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def graphic(c,par):
 # Work areas and an unobstructed front travel lane, all dimensions in metres.
 vertical=[rect(i*.3,0,.0016,3.926,.00012) for i in range(-8,9)]
 horiz=[rect(0,i*.3,4.926,.0016,.00014) for i in range(-6,7)]
 geom(c,par,'台面网格 300 mm','Shell',vertical+horiz)
 def tape(name,x,y,w,h,base,mark):
  lines=[];stripes=[]
  for side in [-1,1]:
   for cx,cy,l,t in [(x,y+side*h/2,w+.03,0),(x+side*w/2,y,h-.03,pi/2)]:
    lines.append(rect(cx,cy,l,.030,.00039,t))
    n=round(l/.051)
    for k in range(n):
     s=l*((k+.5)/n-.5)
     stripes.append([(cx+(s+u)*cos(t)-v*sin(t),cy+(s+u)*sin(t)+v*cos(t),.00052) for u,v in [(-.018,-.015),(.004,-.015),(.018,.015),(-.004,.015)]])
  geom(c,par,name+' · 底色',base,lines)
  geom(c,par,name+' · 斜纹',mark,stripes)
 tape('双臂装配',0,0,1.28,.94,'Glacier','Jade')
 for side in [-1,1]:tape('原料' if side>0 else '成品',side*1.79,1.35,.93,.88,'Warning','Gasket')
 tape('视觉检测',0,1.35,1.16,.71,'Glacier','Indigo')
 # Stations face south. Keep the open front edge clear for access.
 dash=[];white=[];arrows=[]
 for sign in [-1,1]:
  for i in range(14):
   dash.append(rect(sign*(.075+i*.112),-1.40,.066,.021,.00058))
  for i in range(16):
   white.append(rect(sign*1.79,-1.11+.123*i,.024,.071,.00058))
  for i in range(5):
   a=i*pi/10+pi/20
   dash.append(rect(sign*(1.55+.24*sin(a)),-1.16-.24*cos(a),.048,.021,.00058,sign*a))
  for y in [-.33,.41]:
   for j in [-1,1]:arrows.append(rect(sign*1.79+j*.066,y+sign*.02,.084,.023,.00062,sign*j*.65))
  for x in [-.39,.39]:
   for j in [-1,1]:arrows.append(rect(x+.024,-1.40+j*.069,.09,.022,.00062,j*.70))
 geom(c,par,'车辆横向引导','Jade',dash)
 geom(c,par,'车辆纵向引导','Glacier',white)
 geom(c,par,'物流方向','Jade',arrows)
 # Small approach brackets at the front of the deck.
 q=[]
 for side in [-1,1]:
  q.extend([rect(side*1.79,-1.725,.56,.022,.00067),rect(side*1.79+.27,-1.648,.02,.132,.00067),rect(side*1.79-.27,-1.648,.02,.132,.00067)])
 geom(c,par,'车辆停靠点','Glacier',q)
def deck(c,root,src):
 originals={o.name.split('.')[0]:o for o in src.objects}
 ref=originals['07  巡检沙盘']
 arena=duplicate(c,ref,root);arena.name='5×4  巡检沙盘'
 base=fresh(c,'5×4  沙盘底板',arena);guard=fresh(c,'5×4  三面围栏',arena)
 for key in ('Foundation_0865','Deck_0866'):
  o=duplicate(c,originals[key],base);rename_mesh(o,key+' 5×4')
  stretch(o,0,2.23);stretch(o,1,2.13)
 graphic(c,base)
 def member(key,x,y,axis=None,delta=0):
  o=duplicate(c,originals[key],guard);o.location.x=x;o.location.y=y
  if axis!=None:
   rename_mesh(o,key+' 5×4');stretch(o,axis,delta)
  return o
 X=2.465;Y=1.965
 for sign in [-1,1]:
  for name in ['Frame_1094','Frame_1095','Skirt_1096']:member(name,sign*X,0,1,2.13)
  for i in range(10):
   y=-Y+i*2*Y/9
   for name in ('Post_1097','Cap_1098'):member(name,sign*X,y)
   if i!=9:member('Glass_1093',sign*X,y+Y/9,1,2*Y/9-.022-1.810)
 for name in ['Frame_1123','Frame_1124','Skirt_1122']:member(name,0,Y,0,2.23)
 for i in range(11):
  x=-X+i*2*X/11
  member('Glass_1121',x+X/11,Y,0,2*X/11-.024-2.698)
  if i:
   for name in ('Post_1125','Cap_1126'):member(name,x,Y)
   member('Channel_1127',x,Y-.014)
def assets(c,root,src,parts):
 source=next(o for o in src.objects if o.parent is None)
 for node in [o for o in src.objects if o.parent==source and o.name[:2] in parts]:
  objs=[node]+list(node.children_recursive)
  clones={o:duplicate(c,o) for o in objs}
  for o,q in clones.items():q.parent=clones.get(o.parent,root)
  q=clones[node];q.location.x,q.location.y=parts[node.name[:2]]
def updated(s,num,title,key,cat,group):
 c=D.collections.new(f'{num}  {title}');s.collection.children.link(c)
 c.use_fake_user=True;c.asset_mark()
 for tag in ('柔性产线','5×4 m',key):c.asset_data.tags.new(tag)
 root=fresh(c,'FL  |  '+key);root['asset_id']=key
 src=D.collections[meta[1]['collection']]
 if num==22:
  source=next(o for o in src.objects if not o.parent)
  clones={o:duplicate(c,o) for o in src.objects if o!=source}
  for o,q in clones.items():q.parent=clones.get(o.parent,root)
  zone=fresh(c,'5×4 m  操作通道边线',root)
  corners=[];marks=[]
  for i in [-1,1]:
   for j in [-1,1]:
    corners.extend([rect(i*2.24,j*1.974,.52,.052,.00055),rect(i*2.474,j*1.714,.052,.468,.00055)])
   for k in range(-10,11):marks.append(rect(k*.18,i*1.974,.117,.025,.00055))
   for k in range(-7,8):marks.append(rect(i*2.474,k*.19,.025,.12,.00055))
  geom(c,zone,'范围角标','Indigo',corners);geom(c,zone,'边界标线','Jade',marks)
 else:deck(c,root,src)
 if num==20:
  assets(c,root,src,{'01':(-1.30,-.96),'02':(1.32,-.97),'03':(0,0),'04':(0,1.35),'05':(1.79,1.35),'06':(-1.79,1.35)})
 b.context.view_layer.update()
 lo,hi=bounds(c.objects);size=hi-lo
 assert np.allclose(size,[5,4,.3645 if num==21 else .697],atol=1e-6) and abs(lo[2])<1e-6,(lo,hi)
 print('BOUNDS',key,lo,hi,flush=True)
 c.asset_data.description=title+'  /  5000 × 4000 mm  /  台面高 97.5 mm'
 m=dict(id=key,display_name=title,category=group,collection=c.name,file=cat+'/'+key+'.glb',preview='previews/'+key+'.png',mesh_objects=sum(o.type=='MESH' for o in c.objects),blender_bounds_m=[v.round(7).tolist() for v in (lo,hi)],blender_extents_m=size.round(7).tolist(),pivot_in_source_m=[0.,0.,-.0975],yaw_in_source_deg=0)
 return c,m
def make(path,exporting=False,center=False):
 b.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
 b.context.preferences.filepaths.save_version=0
 s=b.context.scene
 assert len([c for c in D.collections if c.asset_data])==19
 if not center:
  for c in list(s.collection.children):s.collection.children.unlink(c)
 extras=[]
 if exporting:
  nt=D.materials['Acrylic'].node_tree;bs=nt.nodes.get('Principled BSDF');out=nt.nodes.get('Material Output')
  nt.links.new(bs.outputs[0],out.inputs['Surface']);bs.inputs['Alpha'].default_value=.17
 for args in [(20,'实训沙盘 5×4 m','populated_sandbox_5x4','assemblies','总成'),(21,'空沙盘 5×4 m','training_sandbox_5x4','platforms','沙盘'),(22,'含通道占地 5×4 m','zone_5x4','assemblies','布置')]:
  c,m=updated(s,*args);extras.append(m)
  if exporting:
   b.ops.object.select_all(action='DESELECT')
   for o in c.objects:o.select_set(True)
   assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(A/m['file']),export_format='GLB',export_yup=True,use_selection=True,export_lights=False,export_cameras=False,export_animations=False,export_materials='EXPORT',export_extras=False,export_image_format='AUTO')
  else:
   with b.context.temp_override(id=c):
    assert 'FINISHED' in b.ops.ed.lib_id_load_custom_preview(filepath=str(A/m['preview']))
  s.collection.children.unlink(c)
  b.context.view_layer.update()
 if exporting:
  (W/'models.json').write_text(json.dumps(meta+extras,indent=2,ensure_ascii=False))
  return
 assert extras==json.loads((W/'models.json').read_text())[19:]
 if center:
  assert len(s.objects)==131
 else:
  s.collection.children.link(D.collections[extras[0]['collection']])
  for scr in [D.screens['Layout'],D.screens['Animation']]:
   for ar in scr.areas:
    if ar.type=='VIEW_3D':
     v=ar.spaces.active.region_3d;v.view_distance=6.15 if ar.width<800 else 5.95
     v.view_location=(0,0,.2)
 note=D.texts.get('00  柔性产线资产使用说明') or D.texts.new('00  柔性产线资产使用说明')
 note.use_fake_user=True;note.cursor_set(len(note.lines)-1);note.write('\n20 为 5 × 4 米完整沙盘，21 是同尺寸空沙盘，22 是含通道的 5 × 4 米场地方案，使用原 2.77 × 1.87 米沙盘。三选一使用。\n')
 b.context.view_layer.update()
 b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
if '--export' in sys.argv:make(A/'flexible_line.blend',True)
else:
 make(A/'flexible_line.blend')
 make(R/'exports/debug_center_with_assets.blend',center=True)
