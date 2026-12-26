import math,json,os
from pathlib import Path
from shapely.geometry import box,MultiPolygon,Polygon
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
import numpy as np
F=Path(os.environ['F'])
def geo(l):
 g=[]
 for x,y,a in l:
  def place(rect):
   return translate(rotate(box(*rect),a+180,origin=(0,0)),xoff=x,yoff=y)
  g.append([place((-.75,-.35,.75,.35)),*[place((p-.19,-.764,p+.19,-.424)) for p in [-.375,.375]]])
 return g
def report(l):
 assert len(l)==24 and all(a==0 for _,_,a in l)
 g=geo(l);p=[unary_union(t).convex_hull for t in g]
 banks=[unary_union(p[j:j+3]).convex_hull for j in range(0,24,3)]
 for i in range(0,24,6):
  assert all(abs(l[i+j][1]-l[i][1])<1e-6 for j in range(6))
  assert all(abs(l[i+j][0]-l[j][0])<1e-6 for j in range(6))
  assert all(abs(l[i+j+1][0]-l[i+j][0]-1.5)<1e-6 for j in [0,1,3,4])
  assert abs(l[i+2][0]+l[i+3][0])<1e-6
 assert all(p[i].intersection(p[j]).area<1e-6 for i in range(24) for j in range(i))
 assert all(abs(v.bounds[2]-v.bounds[0]-4.50)<1.e-6 for v in banks)
 rows=min(p[i].distance(p[i+6]) for i in range(18))
 aisle=min(banks[i].distance(banks[i+1]) for i in range(0,8,2))
 bottom=unary_union(p).bounds
 return dict(rows=4,per_row=6,desks_per_bank=3,banks=8,bank_length=4.5,center=round(aisle,3),interrow=round(rows,3),
   desk_pitch=round(l[6][1]-l[0][1],3),west=round(7.50+bottom[0],3),east=round(7.38-bottom[2],3),
   front=round(bottom[1]+14.774,3),rear_to_sand=round(min(v.distance(box(2.45,4.65,5.45,7.65)) for v in p),3),
   free_gap=round(min(banks[i].distance(banks[j]) for i in range(8) for j in range(i)),3),bounds=[round(x,3) for x in bottom])
