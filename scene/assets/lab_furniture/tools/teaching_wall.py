zoom=4.1
mat('Whitecoat','f2f2ee',.02,.6);mat('Silicate','dbdfdf',.04,.7);mat('Chamfer','202e3e',.6,.36)
mat('Linen','b9b7b0',.09,.54);mat('Ashwood','cda984',.02,.5);mat('Maple','d2b08a',.02,.51);mat('Beech','c4a17c',.02,.5)
group('01  墙面基层及收边',color=8)
box('Stone',(0,-39,1700),(8400,78,3400),3)
for i in [-1,1]:
 box('Whitecoat',(i*4172,-105,1734),(56,54,3332),1.5)
box('Charcoal',(0,-106,37.5),(8400,56,75),.8)
box('Frame',(0,-127,79),(8400,13,8),1.2)
finish('墙板基层与深灰金属踢脚线')
group('02  中央屏幕安装面',color=5)
box('Ink',(0,-89,1741.5),(6320,22,3317),1)
# Each finish module is independent of the removable screen and speakers.
for i in [-1,1]:
 x=i*2744
 box('Silicate',(x,-117,1727),(748,34,2142),1.8)
 box('Whitecoat',(x,-117,3089),(748,34,574),1.8)
 box('Silicate',(x,-115,367),(748,30,568),1.6)
 box('Alloy',(i*2355,-124,1727),(18,48,2150),2.5)
 box('Slate',(i*3137,-125,1741.5),(30,50,3317),1)
 box('Teal',(i*3137,-151,1741.5),(7,2,3317),.9)
box('Whitecoat',(0,-110,1649),(4680,20,1987),1)
box('Whitecoat',(0,-125,3013),(4680,50,725),3)
box('Ink',(0,-120,2646),(4680,40,9),1.5)
box('Teal',(0,-150.75,2656),(4680,1.5,8),.6)
for i in range(4):box('Silicate',((i-1.5)*1170,-115,367),(1166,30,568),1.5)
box('Alloy',(0,-130,657),(4680,32,13),2)
box('Whitecoat',(0,-131,3388),(6312,62,24),2)
finish('屏幕安装墙与浅灰分缝饰面')
for i in [-1,1]:
 group('03  左翼格栅' if i<0 else '04  右翼格栅',color=2)
 box('Charcoal',(i*3651,-93,1741.5),(986,30,3317),3)
 for j in range(22):
  x=i*(3187+44*j)
  box(['Maple','Ashwood','Maple','Beech','Ashwood','Ashwood'][j%6],(x,-128,1741.5),(30,40,3317),2)
 finish('竖向浅木饰条 '+('左' if i<0 else '右'))
group('05  可独立更换的立体字',color=6)
emboss('“人工智能+”工学一体化学习工作站','立体字  |  人工智能工学一体化',55,-155.5,3013,3548,11,'Ink',1.12,'STHeiti Medium.ttc')
for j,h in enumerate((115,208,160)):
 box(['Teal','Ink','Steel'][j],(-1848+43*j,-156,3014),(27,12,h),4)
finish('标识  |  识别色饰条')
def extra_lights():
 global mounted
 for li in D.lights:li.energy*=.58
 mounted=reference('board',(0,-.12,1.015))
 for m0 in (M['Whitecoat'],M['Silicate']):m0.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.26
 sheet('背景乳胶漆',[(-50,.004,-1),(50,.004,-1),(50,.004,18),(-50,.004,18)],'d9dee4')
 softbox('正上方柔光',(0,-.44,1.2),(0,0,.4),1.7,.3,26,(1,.96,.87))
def prepare_shot(n):mounted.hide_render=n=='plain'
custom.update(mount_y_mm=-120,board_lower_edge_mm=1015,side_clearance_mm=280)
shot={'hero':((-4.36,-11.8,3.25),(-.51,-.02,1.62),45,2800,1440),'front':((0,-14.15,1.8),(0,0,1.658),51,2720,1350),'plain':((3.24,-11.52,3.17),(.38,0,1.708),44,2450,1280)}
