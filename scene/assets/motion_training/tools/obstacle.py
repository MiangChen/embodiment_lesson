zoom=2.0
mat('Foam','e35b42',0,.71);mat('FoamDark','bd3f35',0,.76);mat('Tube','f0f1eb',.15,.36);mat('Base','263747',.25,.41);mat('Yellow','ffc326',.12,.31);mat('Reflect','f4e0a0',.03,.3,.3);mat('Black','1c242d',.15,.38)
group('01  低跨栏  |  可折叠')
for x in [-600,600]:
 box('Base',(x,0,18),(420,570,36),3)
 for y in [-215,215]:
  beam('Tube',(x,y,28),(x,y,270),24,24,2)
 box('Tube',(x,0,238),(420,24,24),2)
 box('Foam',(x,0,205),(380,38,58),7)
 for y in [-180,180]:
  box('Yellow',(x,y,30),(300,10,6),1)
finish('跨栏框架与软撞条')
group('02  缓冲软垫  |  可拆')
for x in [-600,600]:
 box('FoamDark',(x,-310,75),(460,70,150),12)
 box('Foam',(x,-310,165),(460,70,35),10)
 box('Reflect',(x,-347,113),(260,3,34),1)
finish('侧向缓冲垫')
group('03  反光标志桶')
for x in [-820,-275,275,820]:
 cyl('Base',(x,325,12),54,24,n=32)
 cyl('Foam',(x,325,105),36,186,n=32,r2=29)
 for z in [82,135]:
  box('Reflect',(x,325-32,z),(58,4,13),1)
 box('Black',(x,325,201),(32,32,14),2)
finish('标志桶与反光条')
custom.update(overall_mm=[1800,900,225],bars=2,bumpers=2,reflective_cones=4,soft_pad='EVA')
shot={'hero':((-2.83,-3.32,2.22),(-.15,.03,.21),49,2650,1700),'front':((0,-3.62,.75),(0,0,.18),-3.82,2550,1220),'detail':((-.63,-1.48,.86),(-.49,-.32,.25),54,2200,1450)}
