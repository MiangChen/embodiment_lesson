import sys,os
sys.path.insert(0,os.environ['F'])
from eyes import *
from triples import grid
h=1.18
l=grid(2.10,-10.80,2.60)
assert all(i[2]==0 for i in l)
data={'layout':l,'lower_edge':h,'target':[0,-14.774,h+.606]}
def check(height):
 dg=b.context.evaluated_depsgraph_get()
 hits=[];seen=[]
 for i,o in enumerate(units):
  for x in [-.375,.375]:
   p=o.matrix_world@Vector((x,-.594,height));count=0
   for u in np.linspace(-.95,.95,17):
    for v in np.linspace(-.53,.53,11):
     t=Vector((u,-14.774,h+.606+v));vec=t-p
     hit=s.ray_cast(dg,p,vec.normalized(),distance=vec.length-.001)
     if abs(u)<.00001 and abs(v)<.00001:hits.append(int(not hit[0]))
     count+=int(not hit[0])
   seen.append(count)
 return dict(center_by_seat=hits,clear_centers=sum(hits),samples_per_seat=187,samples_visible=seen,average=round(sum(seen)/len(seen)/187*100,2),minimum=round(min(seen)/187*100,2))
test(l,bottom=h)
for ey in [1.15,1.2,1.25]:
 q=check(ey);print(ey,q,flush=True);data[str(ey)]=q
(F/'exact.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
