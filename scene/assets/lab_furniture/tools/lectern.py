group('01  讲台  |  1400 × 800 × 750',color=8)
panel('Ivory',(0,0,736),1400,800,28,23,'top')
panel('Ash',(0,0,720),1396,796,4,23,'top')
panel('Ink',(0,0,710),1364,760,16,23,'top')
finish('台板  |  白色耐磨饰面与圆角封边')
for i in [-1,1]:
 x=i*620
 for j in [-1,1]:
  y=j*285
  cyl('Rubber',(x,y,6),28,12,n=32,r2=25)
  cyl('Al',(x,y,20),13,16)
 box('Ink',(x,0,45),(88,678,34),8)
 box('Ash',(x,0,65),(82,672,6),1)
 box('Porcelain',(x,0,385),(74,672,634),10)
 box('Porcelain',(x,-328,385),(78,27,634),6)
 box('Porcelain',(x,324,385),(78,32,634),6)
 for j in [-1,1]:
  box('Ash',(i*657,292*j,385),(1.5,3,610),.5)
 for z in [115,653]:
  for y in (-276,276):bolts(i*657.5,y,z,6,'Al',(0,90*i,0))
 box('Ink',(i*657.4,0,488),(1.6,494,61),.75)
 for j in range(20):
  box('Steel',(i*658.5,19*(j-9.5),488),(1.6,6,35),.7,(21,0,0))
 for j in range(11):
  box('Steel',(i*657.4,0,144+11*j),(1.3,296,4),.55)
 box('Teal',(i*658.1,216,488),(1,8,35),.4,(21,0,0))
finish('左右钢制落地侧板  |  散热口与调平脚')
group('02  学生侧  |  前挡板与铭牌',color=5)
box('Porcelain',(0,332,428),(1160,32,548),6)
box('Ash',(0,337,150),(1160,24,8),3)
box('Ink',(0,349,428),(1190,6,478),2)
box('Porcelain',(0,355,379),(1184,10,372),4)
for x in [-587,587]:box('Ivory',(x,358,428),(13,12,493),4)
box('Teal',(0,357,567),(1168,5,5),1.3)
for x in range(-24,25):
 box('Ash',(x*21,360.25,254),(6,1.4,70),.65,(0,-25,0))
finish('前挡板  |  哑光铝饰条与通风条')
plate('school',0,352.4,616,418,85).rotation_euler.z=pi
group('03  教师侧  |  带锁设备柜',(440,0,0),8)
box('Porcelain',(0,-5,399),(285,616,606),5)
box('Ink',(0,-316,400),(275,6,585),2)
box('Pearl',(0,-326,398),(263,16,562),5)
for z in [167,549]:
 for i in range(5):box('Steel',(0,-334.1,z+i*10),(179,1.7,4.6),.8)
box('Ink',(-90,-338,399),(19,8,122),3)
for z in [355,443]:box('Al',(-90,-347,z),(10,17,10),2)
box('Frame',(-90,-357,399),(11,11,108),3)
cyl('Al',(-90,-336,496),10,6,front);box('Rubber',(-90,-340,496),(3,2,10),.8)
for z in (223,555):cyl('Al',(132,-330,z),5,44,n=20)
finish('设备柜门与把手')
group('04  教师控制区',color=6)
panel('Ink',(312,-239,752),202,78,4,8,'top')
finish('投屏与音量控制面板')
plate('controls',312,-239,754.1,192,65,top=True)
for j in range(5):
 x=312+(156+j*306-768)/8
 cyl('MintLED' if j==0 else 'Steel',(x,-239,755),9.2,2)
 cyl('Graphite',(x,-239,756.3),7.8,1.9)
box('Charcoal',(-561,263,751.5),(172,105,3),1)
for x in [-612,-570,-529]:
 box('Carbon',(x,273,753.6),(22,12,2),1)
 box('Sky',(x,276,754.7),(16,3,.6),.2)
cyl('Steel',(-509,241,754),7,2);cyl('Rubber',(-509,241,755.25),5,.8)
box('Al',(-573,241,754),(85,9,2),.85)
cyl('Frame',(590,298,751),30,2,n=48);cyl('Rubber',(590,298,752),25,1.6,n=48)
box('Al',(590,306,753),(34,17,3),1.5)
finish('控制键、信号接口与穿线盖')
group('05  倾斜托架  |  40°',(-155,10,750),5)
panel('Charcoal',(0,130,4),587,322,8,16,'top')
panel('Steel',(0,130,10),568,304,4,14,'top')
for side_i in [-1,1]:
 vs=[(side_i*233+x,y,z) for x in (-10,10) for y,z in [(15,12),(264,12),(264,31-22/cos(radians(40))+264*math.tan(radians(40))),(15,31-22/cos(radians(40))+15*math.tan(radians(40)))]]
 fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 push('Graphite',(0,0,0),vs,fs,(0,0,0))
 for yy,zz in [(236,49),(236,141),(103,40)]:bolts(244*side_i,yy,zz,7,'Al',(0,90*side_i,0))
box('Ink',(0,249.5,106),(446,25,188),3)
for i in range(-16,17):box('Steel',(i*11,262.25,125),(4,1.4,62),.65)
box('Ink',(0,152,60),(446,35,96),4)
finish('斜面支撑与后置散热护板')
group('06  教师屏幕  |  23.85 英寸',(-155,10,781),5)
G.rotation_euler.x=radians(-50)
panel('Charcoal',(0,11,169),566,338,22,13)
panel('Night',(0,-1.5,169),562,333,3,11)
box('MintLED',(248,-3.25,10),(8,1,1.7),.45)
finish('内嵌显示屏')
plate('lesson',0,-3.15,170,528,297,e=.7)
# Bring the exact same keyboard and mouse as the student unit into a local group
group('07  键盘及鼠标',(-207,-205,750),8)
with b.data.libraries.load(str(P.parent/'training_workstation/ai_workstation.blend'),link=False) as (src, dst):
 dst.objects=['紧凑键盘','无线鼠标']
for o in dst.objects:
 assert o;C.objects.link(o);o.parent=G
panel('Mat',(245,2,1),112,166,2,11,'top')
finish('鼠标垫')
dst.objects[1].location.z=.002
custom.update(top_mm=[1400,800,750],incline_deg=40,display_in=round(math.hypot(528,297)/25.4,2))
shot={'hero':((1.67,-2.92,1.91),(0,.005,.48),64,2520,1930),'front':((-1.53,3.28,1.62),(0,.01,.485),66,2560,1840),'detail':((.24,-1.68,2.24),(-.01,-.031,.848),45,2380,1490)}
