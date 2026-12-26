stage='wall'
mat('Enamel','203532',.03,.52)
mat('Pencil','f1f3e4',.01,.36)
mat('Rim','a9afb2',.67,.27)
group('01  挂轨及机背',color=8)
for x in (-1600,-540,540,1600):
 box('Steel',(x,-8,600),(74,16,895),4)
 for z in [200,1000]:
  box('Charcoal',(x,-24,z),(125,16,47),3)
  for j in [-1,1]:bolts(x+j*24,-32,z,5)
for z in [293,913]:box('Frame',(0,-24,z),(3926,16,49),2)
finish('背面  |  四根安装轨与承挂梁')
panel('Frame',(0,-46,600),4102,1181,28,17)
for i in [-1,1]:
 for k in range(4):
  x=i*(240+k*495)
  for q in range(18):box('Night',(x+q*17-145,-48,1190.6),(8,15,.8),.2)
panel('Night',(0,-62,600),4112,1192,8,18)
finish('背面  |  金属后盖与散热槽')
group('02  连续金属包边',color=8)
panel('Rim',(0,-79,600),4120,1200,26,21)
panel('Alloy',(0,-94,600),4118,1198,4,20)
panel('Charcoal',(0,-98,600),4112,1192,4,17)
panel('Night',(0,-101,600),4100,1180,2,14)
finish('包边  |  铝合金圆角与密封条')
for i in [-1,1]:
 group('03  左磁性书写板' if i<0 else '04  右磁性书写板',(i*1510,0,0),6)
 panel('Enamel',(-i*7,-104,600),1084.7,1168,4,5)
 finish('左翼  |  哑光书写面' if i<0 else '右翼  |  哑光书写面')
 # Two magnetically retained touch pens. No projecting chalk trough.
 box('Rubber',(-i*369,-106.5,91),(177,1,14),.45)
 cyl('Pencil' if i<0 else 'Alloy',(-i*369,-107.5,91),2.5,153,side,24)
 cyl('Night',(-i*442,-107.6,91),2.4,8,side,24)
 cyl('Teal',(-i*303,-107.6,91),2.4,6,side,24)
 finish('左触控笔' if i<0 else '右触控笔',(-i*369,-107,91))
group('05  中置触控显示  |  86 英寸',color=5)
panel('Night',(0,-103.95,600),1919.6,1168,3.9,3)
finish('屏体  |  低反射盖板')
act=plate('lesson',0,-106,606,1904,1071,e=.82);act.name='课件  |  手眼标定  ·  3840 × 2160'
M['lesson'].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.43
group('06  拾音与镜头',color=5)
panel('Charcoal',(0,-106.5,1161.5),244,34,1.5,16)
for m,r0,yy in [('Frame',13,-107.5),('Carbon',11,-108.1),('Glass',8,-108.7),('Glare',4,-109.3)]:
 cyl(m,(0,yy,1161.5),r0,.7,front,48)
cyl('Ash',(-2.8,-109.71,1165),1.24,.35,front,20)
for i in [-1,1]:
 for x in (35,57,79,101):cyl('Carbon',(i*x,-107.6,1161.5),2.15,.8,front,16)
finish('顶部  |  一体式镜头及拾音孔')
group('07  屏下操作区',color=4)
panel('Charcoal',(0,-106.4,42),1918,48,1.5,6)
for i in [-1,1]:
 for j in range(94):
  x=i*(363+j*6.1)
  for k in range(4):cyl('Carbon',(x+(k%2)*2.9,-107.32,33+k*6.1),1.7,.4,front,10)
finish('下沿  |  左右扬声孔阵列')
for k in range(6):
 x=-197+([130,376,619,933,1243,1510][k]-852)*.125
 wd,ht=[(12,5),(15,7),(15,7),(17,7),(12,11),(8,8)][k]
 if k!=5:
  box('Frame',(x,-107.6,47),(wd+2,1.25,ht+2),.5)
  box('Carbon',(x,-108.35,47),(wd,.5,ht),.2)
  box('Sky' if k in [1,2] else 'Steel',(x,-108.63,48),(wd-2,.5,1.8),.18)
 else:
  cyl('Steel',(x,-107.6,47),4.5,1,front,24);cyl('Carbon',(x,-108.2,47),2.9,.4,front,24)
for i in range(5):
 x=132+i*33
 cyl('Steel',(x,-107.44,42),9.5,1.1,front,32);cyl('Graphite',(x,-108.27,42),8,.8,front,32)
 if i>=2:box('Ash',(x,-108.87,42),(7,.5,1.1),.18)
 if i==4:box('Ash',(x,-108.85,42),(1.1,.54,7),.18)
 if i==0:
  for j in [-1,1]:beam('Ash',(x+j*4,-108.87,42),(x,-108.87,46),.55)
  box('Ash',(x,-108.87,40),(5.7,.5,4),.2)
 if i==1:
  box('Ash',(x,-108.87,42),(8,.52,6),.2)
  box('Charcoal',(x,-109.15,42),(6,.25,4),.1)
 if i==2:
  for j in [-1,1]:beam('Ash',(x-4,-108.87,42),(x-1,-108.87,42+j*3),.5)
cyl('MintLED',(307,-108,42),12,1,front,48);cyl('Night',(307,-109,42),10.5,1,front,48)
cyl('WhiteLED',(307,-109.6,42),5,.3,front,36);cyl('Night',(307,-109.78,42),4,.13,front,36)
box('WhiteLED',(307,-109.87,46),(1,.18,5),.06)
finish('下沿  |  输入接口、音量键及电源按键')
plate('board_io',-197,-108,31,213,16)
custom.update(active_mm=[1904,1071],diagonal_in=round(math.hypot(1904,1071)/25.4,4),side_module_width_mm=1100,front_plane_y_mm=-106)
assert math.hypot(1904,1071)/25.4>=86
shot={'hero':((-2.26,-6.45,1.68),(-.185,-.04,.585),51,2880,1420),'front':((0,-6.5,.6),(0,0,.6),-4.62,3000,1160),'detail':((-.9,-1.63,.47),(-.05,-.1,.192),63,2048,1100)}
