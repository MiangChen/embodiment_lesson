zoom=1.8
def extra_lights():
 D.lights['前补光'].energy*=.29
 D.lights['右补光'].energy*=.64
 D.lights['窗光'].energy*=.80
 bg.inputs[1].default_value=.29
run('laminate');timber(rough=.68)
mat('BirchEdge','b6956f',.0,.7);mat('Core','9c7752',.0,.69);mat('Fastener','897763',.38,.36);mat('Bit','4f3b29',.05,.62)
def xz(m,profile,y,w):
 area=sum(a[0]*q[1]-a[1]*q[0] for a,q in zip(profile,profile[1:]+profile[:1]))
 ring=profile if area>0 else profile[::-1]
 n=len(ring);vs=[(x,yy,z) for yy in [y-w/2,y+w/2] for x,z in ring]
 fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+((i+1)%n),(i+1)%n) for i in range(n)]
 push(m,(0,0,0),vs,fs,(0,0,0))
a=radians(15);pitch=math.tan(a);H=1350*pitch;T=18;th=T/cos(a)
def z(x):return (1800-abs(x))*pitch
def fasten(x,y,h,deg):
 A=rot((0,deg,0));r=Vector((x,y,h))
 cyl('Fastener',r-A@Vector((0,0,.17)),3.65,.40,A,20)
 for u,v in [(4.7,.7),(.7,4.7)]:box('Bit',r+A@Vector((0,0,.052)),(u,v,.04),0,A)
def side_lines(x1,x2,top,off):
 for side0 in (-1,1):
  for j in range(1,8):
   d=off*j/8
   xend=x2 if x1<0 else min(x2,1800-(d+.55)/pitch)
   xz('Core',[(x1,top(x1)-d),(xend,top(xend)-d),(xend,top(xend)-d-.42),(x1,top(x1)-d-.42)],side0*659.995,.064)
group('01  中段  |  900 × 1320 复合板平台',color=5)
box('AshGrain',(0,0,H-9),(899.4,1320,18),.75)
side_lines(-449.25,449.25,lambda x:H,18)
for x in [-425,0,425]:
 for y in [-643,-216,216,643]:fasten(x,y,H,0)
wooduv(finish('平台面板  |  18 mm'),.27)
for y in (-643,-216,216,643):box('AshGrain',(0,y,(H-18)/2),(899.4,18,H-18),.84)
for x in [-440.6,0,440.6]:
 for cy,width in [(0,414),(-429.5,409),(429.5,409)]:
  box('AshGrain',(x,cy,(H-18)/2),(18,width,H-18),.35)
wooduv(finish('中段腹板与横撑'),1.51)
for sg in (-1,1):
 group('02  左坡  |  复合板' if sg<0 else '03  右坡  |  复合板',color=2)
 x0=450.3;foot=1800-th/pitch
 xz('AshGrain',[(sg*x0,z(x0)),(sg*1800,0),(sg*foot,0),(sg*x0,z(x0)-th)],0,1320)
 for s2 in (-1,1):
  for j in range(1,8):
   depth=th*j/8;xe=1800-(depth+.55)/pitch
   xz('Core',[(sg*x0,z(x0)-depth),(sg*xe,z(xe)-depth),(sg*xe,z(xe)-depth-.42),(sg*x0,z(x0)-depth-.42)],s2*659.995,.064)
 for x in (483,872,1260,1630):
  for y in [-643,-216,216,643]:fasten(sg*x,y,z(x),15*sg)
 wooduv(finish('坡板  |  坡角 15°，底边斜切'),sg*.65)
 for y in [-643,-216,216,643]:
  xz('AshGrain',[(sg*x0,0),(sg*foot,0),(sg*x0,z(x0)-th)],y,18)
 for x in [460,875,1263,1600]:
  for cy,width in [(0,414),(-429.5,409),(429.5,409)]:
   xz('AshGrain',[(sg*(x-9),0),(sg*(x+9),0),(sg*(x+9),z(x+9)-th),(sg*(x-9),z(x-9)-th)],cy,width)
 wooduv(finish('三角侧板及内部横撑'),.61+sg*.4)
custom.update(angle_deg=15,level_run_mm=900,each_ramp_run_mm=1350,upper_surface_mm=round(H,2),clear_width_mm=1320,ply_mm=18)
shot={'hero':((-3.88,-4.58,2.62),(-.18,-.045,.15),53,2760,1570),'front':((0,-5.2,1.21),(0,0,.17),-4.19,2700,1030),'detail':((1.73,-2.23,1.12),(.47,-.45,.301),66,2070,1350)}
