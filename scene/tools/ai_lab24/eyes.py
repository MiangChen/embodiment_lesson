import bpy as b,numpy as np,math,os,json,sys
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(os.environ['U']);F=Path(os.environ['F']);b.ops.wm.open_mainfile(filepath=str(P/'ai_workstation.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
source=b.data.collections['AI 工训桌  |  一桌两凳']
s.collection.children.unlink(source)
for c in list(s.collection.children):s.collection.children.unlink(c)
units=[]
for i in range(24):
 o=b.data.objects.new('desk'+str(i),None);s.collection.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=source;units.append(o)
def test(layout,eye=1.2,bottom=1.015,detail=False):
 for i, (x,y,ang) in enumerate(layout):
  o=units[i];o.location=(x,y,0);o.rotation_euler.z=math.radians(ang+180)
 b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
 results=[];blocked={};n=0;mid=0
 target=[Vector((u,-14.774,bottom+.606+v)) for u in np.linspace(-.93,.93,9) for v in np.linspace(-.53,.53,5)]
 for i,o in enumerate(units):
  for x in [-.375,.375]:
   p=o.matrix_world@Vector((x,-.594,eye));count=0
   for j,t in enumerate(target):
    v=t-p
    hit=s.ray_cast(d,p,v.normalized(),distance=v.length-.002)
    if hit[0]:
     k=hit[4].name;blocked[k]=blocked.get(k,0)+1
    else:
     if j==22:mid+=1
     count+=1
   results.append(count)
 out=dict(avg=round(float(np.mean(results))/45*100,1),worst=round(float(np.min(results))/45*100,1),center=mid,above80=int(sum(x>=36 for x in results)))
 if detail:out.update(per_seat=results,occlusion=blocked)
 return out
