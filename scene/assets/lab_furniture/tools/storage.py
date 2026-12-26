zoom=2.71
run('laminate');timber(rough=.46)
mat('Lacquer','f2f3ef',0,.39);mat('Case','e6e9e8',.01,.46);mat('Foot','384855',.16,.36)
mat('SteelHandle','43505b',.67,.28);mat('Back','d6dad8',.01,.62)
doors=[]
for idx in range(6):
 cx=(idx-2.5)*1000
 colgrp=group('%02d  双门柜  |  1000 × 600 × 750 mm'%(idx+1),(cx,0,0),5)
 box('Foot',(0,31,38),(994,498,76),1.8)
 box('Rubber',(0,-218.2,6),(990,1,11),.22)
 box('Case',(0,25,85),(998,540,18),1.2)
 for si in (-1,1):box('Case',(490*si,25,408),(18,540,628),1.1)
 box('Back',(0,286,408),(962,18,628),.65)
 box('Foot',(0,-236,709),(962,18,26),.76)
 for si in (-1,1):
  for y in [-181,216]:
   for z in range(285,520,32):
    cyl('Frame',(si*480.85,y,z),2.3,.4,side,14)
  for z in [166,623]:
   box('Al',(si*477.8,-209,z),(6.4,64,18),1.7)
   box('Chrome',(si*471.2,-220,z),(8,53,13),1.18)
   for y in [-186,-209]:bolts(si*466.9,y,z,3,'Al',(0,-90*si,0))
 finish('柜体  |  侧板、背板与内退踢脚座')
 box('AshGrain',(0,0,736),(1000,600,28),2)
 wooduv(finish('台面  |  浅色木纹饰面'),cx*.001,2.2)
 box('Case',(0,28,394),(959,491,18),1.25)
 for si in (-1,1):
  for y in [-181,216]:
   cyl('Al',(si*475,y,382),3,12,side,20)
   box('Alloy',(si*475,y,383),(12,12,4),.7)
 shelf=finish('可调层板  |  18 mm',(0,28,394))
 shelf.lock_location[0]=True;shelf.lock_location[1]=True
 for side0 in (-1,1):
  hinge=(side0*497,-266,396)
  dx=side0*250
  box('Lacquer',(dx,-257,396),(496,18,632),2.25)
  for z in (166,623):
   cyl('Al',(side0*462,-246.5,z),17.5,3,front,36)
   box('Alloy',(side0*464,-244,z),(43,3,20),1.3)
   cyl('Chrome',(side0*474,-241,z),5,23,n=24)
   for dz in (-21,21):bolts(side0*462,-246,z+dz,3.7,'Al',(-90,0,0))
  for z in [499,627]:
   box('SteelHandle',(side0*49,-278,z),(14,25,12),2.1)
   cyl('SteelHandle',(side0*49,-246.6,z),5.5,2.8,front,20)
   cyl('Al',(side0*49,-244.2,z),3.25,2,front,16)
  box('SteelHandle',(side0*49,-291,563),(13,12,157),3.1)
  if side0>0:
   cyl('Al',(side0*103,-268.5,616),11,5,front,40)
   cyl('Steel',(side0*103,-271.4,616),7.85,1.6,front,36)
   box('Charcoal',(side0*103,-272.4,616),(2.5,.5,9.5),.25)
  else:
   panel('Ink',(-425,-266.77,647),76,39,1.8,4)
   box('Teal',(-452,-267.89,647),(5,.61,23),1)
  door=finish(('左' if side0==-1 else '右')+'门  |  绕 Z 轴向外开启',hinge)
  door.lock_location=(True,True,True);door.lock_rotation=(True,True,False)
  c=door.constraints.new(type='LIMIT_ROTATION');c.owner_space='LOCAL';c.use_limit_z=True
  c.min_z=radians(-85 if side0<0 else 0);c.max_z=radians(0 if side0<0 else 85)
  door['开启角度']=('−' if side0<0 else '+')+'85°'
  doors.append((door,side0,idx))
  if side0==-1:
   tag=emboss('%02d'%(idx+1),'柜门编号 %02d'%(idx+1),-418,-268.2,647,26,.55,'Pearl',1.12,'Supplemental/DIN Alternate Bold.ttf')
   tag.parent=door;tag.location-=Vector(hinge)*.001
def prepare_shot(n):
 D.lights['柜内补光'].energy=16 if n=='detail' else 0
 for door,si,idx in doors:door.rotation_euler.z=radians(85*si if n=='detail' and idx==2 else 0)
 b.context.view_layer.update()
def extra_lights():
 for li in D.lights:li.energy*=.66
 softbox('柜内补光',(-.16,-.97,.41),(-.16,0,.16),.95,.56,23,(1,.95,.85))
custom.update(modules=6,leaves=12,shelves=6,shelf_mm=18,body_mm=18,top_mm=28,cabinet_depth_mm=600,open_limit_deg=85,open_clearance_mm=460)
shot={'hero':((-4.44,-6.64,2.96),(-.49,-.06,.34),41,3000,1350),'front':((0,-7,1.29),(0,0,.39),-6.64,3000,969),'detail':((-.59,-2.55,1.065),(-.50,-.27,.344),49,2290,1550),'side':((-2.98,-1.55,.975),(-2.30,-.255,.56),62,2100,1340)}
