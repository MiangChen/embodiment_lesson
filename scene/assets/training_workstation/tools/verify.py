import bpy as b,json,hashlib,math,numpy as np,struct
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def bounds(obs):
 pts=[]
 for o in obs:
  if o.type!='MESH':continue
  a=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',a);m=np.array(o.matrix_world)
  pts.append(a.reshape(-1,3)@m[:3,:3].T+m[:3,3])
 a=1000*np.vstack(pts)
 return np.stack((a.min(0),a.max(0),np.ptp(a,0)))
def review():
 s=b.context.scene;d=b.context.evaluated_depsgraph_get()
 root=b.data.objects['00  整体移动'];assert len(root.children)==16
 groups={o.name[:2]:bounds(o.children_recursive) for o in root.children}
 assert np.allclose(groups['01'][2],[1500,700,750],atol=.001)
 for i in ['03','15']:
  assert np.allclose(groups[i][2],[380,340,455],atol=.001) and abs(groups[i][0,2])<.001
  assert groups['01'][0,1]-groups[i][1,1]>73.9
 assert abs(groups['15'][0,0]-groups['03'][1,0]-370)<.001
 assert groups['02'][1,0]<-650
 pc=groups['11'].astype(float)
 assert sum('RTX 5060' in o.name for o in root.children)==1
 assert not any('orin' in o.name.lower() or 'jetson' in o.name.lower() for o in s.objects)
 assert np.allclose(pc[2],[120,360,385],atol=.3) and abs(pc[0,2]-182)<.01
 for k in ['04','05','06','07','08','09','10','12','13','14']:
  g=groups[k];assert np.any(pc[0]>g[1]) or np.any(pc[1]<g[0]),k
 assert groups['04'][1,0]<groups['05'][0,0]
 assert groups['06'][1,1]<groups['05'][0,1]
 assert groups['10'][1,0]<min(groups['05'][0,0],groups['06'][0,0])
 screen=next(o for o in s.objects if o.name.startswith('图文  |  display'))
 screen_hits={}
 for x in [-.375,.375]:
  eye=Vector((x,-.594,1.2));count=0
  for dx in [-.263,0,.263]:
   for dz in [-.147,0,.147]:
    dest=screen.matrix_world@Vector((dx,0,dz))
    ray=dest-eye;hit=s.ray_cast(d,eye,ray.normalized(),distance=ray.length+.002)
    assert hit[0] and hit[4].name==screen.name,(x,dx,dz,hit[4])
    count+=1
  screen_hits['left' if x<0 else 'right']=count
 print('SCREEN',screen_hits,'PC',pc,flush=True)
 bay=groups['16'].astype(float)
 assert abs(bay[0,2]-158)<.01 and abs(bay[1,2]-715)<.01
 assert bay[0,1]>-350 and bay[1,1]<145 and max(abs(bay[:2,0]))<115
 assert abs(pc[0,2]-bounds([next(o for o in s.objects if '托盘、减振条' in o.name)])[0,2]-24)<.01
 # Test the clear volume of the case, its slide-out path, and rear cable access.
 for o in root.children_recursive:
  if o.type!='MESH' or not o.parent.name.startswith(('01  ','16  ')):continue
  a=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',a);m=np.array(o.matrix_world)
  pts=1000*(a.reshape(-1,3)@m[:3,:3].T+m[:3,3])
  ix=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',ix)
  for f in o.data.polygons:
   q=pts[ix[f.loop_start:f.loop_start+f.loop_total]]
   low,high=q.min(0),q.max(0)
   for lo,hi in [(pc[0]+.01,pc[1]-.01),([-55,74.26,215],[55,245,550])]:
    assert not(np.all(high>lo) and np.all(low<hi)),o.name
   if '可拆前挡条' not in o.name:
    assert not(np.all(high>[-60.2,-350,182.01]) and np.all(low<[60.2,74.25,567.2])),o.name
 for x in [-41,41]:
  for y in [-250,38]:
   hit=s.ray_cast(d,Vector((x*.001,y*.001,.1821)),Vector((0,0,-1)),distance=.0002)
   assert hit[0] and '减振条' in hit[4].name and abs(hit[1].z-.182)<1e-5
 # Check front knee zones against actual tabletop, frame and power strip vertices.
 for x in [-375,375]:
  for o in root.children_recursive:
   if o.type!='MESH':continue
   a=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',a);m=np.array(o.matrix_world)
   pts=1000*(a.reshape(-1,3)@m[:3,:3].T+m[:3,3])
   if not (pts[:,2].min()<658 and pts[:,2].max()>454):continue
   ix=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',ix)
   for f in o.data.polygons:
    q=pts[ix[f.loop_start:f.loop_start+f.loop_total]]
    assert not (np.all(q.max(0)>[x-260,-350,455]) and np.all(q.min(0)<[x+260,145,658])),o.name
 for i in ['04','05','06','07','08','09','10','12','13']:
  pts=groups[i];assert pts[0,2]>=749.99 and pts[0,0]>=-750.01 and pts[1,0]<=750.01 and pts[0,1]>=-350.01 and pts[1,1]<=350.01
 assert len([o for o in s.objects if 'd435i_housing' in o.name])==1
 assert not any('传感器' in o.name or '步进电机' in o.name or '俯拍视觉' in o.name or '单片机' in o.name for o in s.objects)
 tilt=next(o for o in s.objects if o.name.startswith('俯仰轴'));p=tilt.matrix_world.translation;a=tilt.matrix_world.to_3x3()@Vector((0,-1,0))
 aim=(p+a*((.76565-p.z)/a.z))*1000
 assert (aim-Vector((-453,-123,765.65))).length<1.5
 hits={}
 for xx,yy,shape in [(-.534,-.09,'圆形'),(-.372,-.09,'六角形'),(-.453,-.173,'方形')]:
  hits[shape]=0
  for i in range(9):
   v=Vector((xx+(i!=8)*.017*math.cos(i*math.pi/4),yy+(i!=8)*.017*math.sin(i*math.pi/4),.78))-p
   dr=v.normalized();hit=s.ray_cast(d,p+.025*dr,dr,distance=v.length)
   hits[shape]+=int(hit[0] and shape in hit[4].name)
 assert min(hits.values())==9,hits
 print('CHECKED',hits,aim,flush=True)
 return dict(screen_visible_samples_per_seat_out_of_9=screen_hits,assumed_eye_height_mm=1200,case_clearances_mm=dict(bay_floor_clearance=round(bay[0,2],2),support_level=round(pc[0,2],2),cable_access_depth_checked=170,front_panel_recess=round(pc[0,1]+350,2),side_frame_gap=round(80-pc[1,0],2)),seat_center_spacing_mm=750,seat_edge_gap_mm=370,knee_space_checked_per_seat_mm=[520,495,203],component_bounds_mm={k:np.round(v,3).tolist() for k,v in groups.items()},camera_center_mm=[round(v*1000,2) for v in p],optical_axis_at_pad_mm=[round(v,2) for v in aim],line_of_sight_samples_clear_out_of_9=hits,mesh_count=sum(o.type=='MESH' for o in root.children_recursive))
b.ops.wm.open_mainfile(filepath=str(P/'ai_workstation.blend'),use_scripts=False,load_ui=False)
assert not b.data.libraries and all(i.packed_file for i in b.data.images if i.source=='FILE')
report={'blend':review()}
raw=(P/'ai_workstation.glb').read_bytes();magic,ver,n,size,typ=struct.unpack_from('<4sIII4s',raw)
assert magic==b'glTF' and n==len(raw) and typ==b'JSON'
j=json.loads(raw[20:20+size]);assert len(j['images'])==9 and all('bufferView' in im for im in j['images'])
assert len(j['scenes'])==1 and len(j['scenes'][0]['nodes'])==1 and not j.get('cameras')
b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=str(P/'ai_workstation.glb'))
report['glb']=review()
for k,v in report['blend']['component_bounds_mm'].items():assert np.allclose(v,report['glb']['component_bounds_mm'][k],atol=.01)
report['sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in P.glob('ai_workstation.*')}
(P/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
