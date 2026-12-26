"""Single modular AI workstation. Dimensions in mm, Blender world in metres."""
import bpy as b,bmesh,numpy as np,json,sys,math,os
from math import pi,cos,sin,radians
from mathutils import Vector,Matrix,Euler
from pathlib import Path
P=Path(__file__).resolve().parents[1];R=P.parent.parent
D=b.data;b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='AI 工训桌  |  双人样机';s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS'
b.context.preferences.filepaths.save_version=0
def col(parent,name,color=5):
 c=D.collections.new(name);parent.children.link(c);c.color_tag='COLOR_0'+str(color);return c
master=col(s.collection,'AI 工训桌  |  一桌两凳',5)
def obj(name,c,data=None,par=None,loc=(0,0,0)):
 o=D.objects.new(name,data);c.objects.link(o);o.parent=par;o.location=Vector(loc)*.001
 if not data:o.empty_display_size=.028
 return o
root=obj('00  整体移动',master)
M={}
def mat(n,h,metal=.0,rough=.38,e=0):
 rgba=tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
 m=D.materials.new(n);m.use_nodes=True;M[n]=m;m.diffuse_color=rgba
 p=m.node_tree.nodes.get('Principled BSDF').inputs;p[0].default_value=rgba;p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if e:p['Emission Color'].default_value=rgba;p['Emission Strength'].default_value=e
for a in [('Ivory','f4f5f1',.03,.25),('Porcelain','e8edef',.21,.33),('Pearl','f9fbfe',.15,.31),('Ash','bdc9d3',.24,.34),('Al','b5bfc8',.78,.29),('Chrome','d2d9e0',.91,.21),('Steel','63788a',.73,.34),('Ink','193045',.31,.32),('Graphite','263342',.29,.37),('Rubber','151f29',.0,.61),('Carbon','080e16',.08,.32),('Glass','071d34',.45,.12),('Glare','205185',.48,.15),('Coral','af1830',.18,.34),('Red','e93328',.12,.26),('Sky','2369da',.1,.31),('PCB','147662',.17,.44),('PCB2','224e78',.17,.42),('Jade','00a58b',.14,.31),('Gold','dda83b',.6,.28),('Caution','ffb924',.12,.34),('WhiteLED','b1e4ff',0,.22,.26),('MintLED','25ffc3',0,.19,2.3),('OrangeLED','ff8331',0,.2,2.0),('BlueLED','3fbcff',0,.18,1.9),('Stop','ff1744',0,.24,1.8),('Mat','425461',0,.78)]:mat(*a)
def group(name,loc=(0,0,0),color=5):
 global C,G
 C=col(master,name,color);G=obj(name,C,None,root,loc);return G
# Buffer primitives into one editable mesh per removable part. Keep rounded edges.
cache={}
def shape(dim,r,segments=3):
 key=(tuple(dim),r,segments)
 if key in cache:return cache[key]
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:v.co=Vector([a*b for a,b in zip(v.co,dim)])
 if r>0:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(r,min(dim)*.48),segments=segments,profile=.5,affect='EDGES')
 bm.verts.index_update();bm.normal_update()
 vs=[tuple(v.co) for v in bm.verts];fs=[[v.index for v in f.verts] for f in bm.faces];bm.free();cache[key]=(vs,fs);return vs,fs
def rot(r):
 if isinstance(r,Matrix):return r
 return Euler(tuple(radians(i) for i in r),'XYZ').to_matrix()
def box(m,p,d,r=0,a=(0,0,0)):
 vs,fs=shape(d,r);push(m,p,vs,fs,a)
def push(m,p,vs,fs,a):
 i=len(V);R=rot(a);pt=Vector(p);V.extend([tuple((pt+R@Vector(v))*.001) for v in vs]);F.extend([tuple(k+i for k in f) for f in fs]);K.extend([m]*len(fs))
def cyl(m,p,r,h,a=(0,0,0),n=32,r2=None):
 if r2==None:r2=r
 vs=[(rad*cos(2*pi*i/n),rad*sin(2*pi*i/n),z) for z,rad in [(-h/2,r),(h/2,r2)] for i in range(n)]
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 push(m,p,vs,fs,a)
front=(90,0,0);side=(0,90,0)
def beam(m,p,q,w,h=None,r=0):
 u=Vector(p);v=Vector(q);R=(v-u).to_track_quat('Z','Y').to_matrix()
 if h:box(m,(v+u)*.5,(w,h,(v-u).length),r,R)
 else:cyl(m,(v+u)*.5,w,(v-u).length,R,20)
def reset():
 global V,F,K
 V=[];F=[];K=[]
reset()
def finish(name,pivot=(0,0,0),parent=None):
 me=D.meshes.new(name);off=Vector(pivot)*.001
 me.from_pydata([Vector(v)-off for v in V],[],F)
 keys=list(dict.fromkeys(K))
 for k in keys:me.materials.append(M[k])
 inds={k:i for i,k in enumerate(keys)};me.polygons.foreach_set('material_index',np.array([inds[k] for k in K],dtype=np.int32));me.update()
 o=obj(name,C,me,parent or G,pivot);reset();return o
def plate(n,x,y,z,w,h,parent=None,top=False,e=0):
 if n not in M:
  mat(n,'ffffff',0,.35);m=M[n];nt=m.node_tree;p=nt.nodes.get('Principled BSDF');tx=nt.nodes.new('ShaderNodeTexImage')
  im=D.images.load(str(P/'materials'/(n+'.png')));im.pack();im.filepath_raw='//materials/'+n+'.png';tx.image=im
  nt.links.new(tx.outputs[0],p.inputs['Base Color'])
  if e:nt.links.new(tx.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=e
 me=D.meshes.new('Print '+n);verts=[(i*w/2000,j*h/2000 if top else 0,0 if top else j*h/2000) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 me.from_pydata(verts,[],[(0,1,2,3)]);me.materials.append(M[n]);uv=me.uv_layers.new()
 for l,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[l].uv=v
 return obj('图文  |  '+n,C,me,parent or G,(x,y,z))
def screw(x,y,z,r=3):
 cyl('Chrome',(x,y,z),r,1.2,n=12);cyl('Graphite',(x,y,z+.63),r*.48,.3,n=6)
def ac(x,y,z,k=1):
 box('Pearl',(x,y,z),(45*k,4,44*k),2)
 for i in [-1,1]:
  box('Carbon',(x+i*7*k,y-2.15,z+8*k),(2.6*k,.6,7*k),.22)
  box('Carbon',(x+i*8*k,y-2.15,z-10*k),(3*k,.6,8*k),.18,(0,i*31,0))
 box('Carbon',(x,y-2.15,z-2*k),(3*k,.6,7*k),.2)
def rj45(x,y,z):
 box('Al',(x,y,z),(16,7,14),.62);box('Carbon',(x,y-3.65,z),(13,.5,9),.12);box('Carbon',(x,y-3.7,z-4),(6,.52,4))
 for t in range(8):box('Gold',(x-4.2+t*1.2,y-4,z+2.65),(.58,.32,2))
 for i in [-1,1]:box('MintLED' if i<0 else 'OrangeLED',(x+i*5.8,y-3.66,z+5.65),(2,.33,1.2))
# Furniture
group('01  工作台  |  1500 × 700 × 750 mm',color=8)
box('Ivory',(0,0,737.5),(1500,700,25),4)
box('Ash',(0,0,723),(1492,692,4),1.7)
box('Ink',(0,0,718),(1470,668,6),2)
finish('三聚氰胺饰面板与封边')
for i in [-1,1]:
 for j in [-1,1]:
  x=688*i;y=281*j
  box('Porcelain',(x,y,371.5),(58,58,687),4)
  box('Ash',(x,y,35),(59,59,20),2)
  cyl('Steel',(x,y,19),12,19);cyl('Rubber',(x,y,6),28,12,r2=26)
  for h in [116,634,681]:
   cyl('Al',(x+i*29.2,y,h),6,1.4,side);cyl('Steel',(x+i*30.1,y,h),3,1,side,6)
 box('Porcelain',(688*i,0,684),(56,506,62),3)
 box('Porcelain',(688*i,0,121),(45,506,46),3)
 box('Porcelain',(0,281*i,687),(1320,46,56),3)
 box('Steel',(688*i,0,649),(47,482,8),2)
box('Porcelain',(0,281,218),(1320,43,66),3)
box('Porcelain',(0,279,531),(1322,25,190),3)
for i in range(39):
 for j in range(3):box('Steel',(-570+i*30,266,501+j*29),(14,1.2,4),.5)
box('Ink',(0,208,623),(1310,115,15),4)
for j in [-1,1]:box('Steel',(0,208+j*55,643),(1310,4,40),1.4)
for i in [-1,1]:box('Porcelain',(i*531,213,670),(27,84,92),3)
finish('白色喷塑钢架  |  走线槽及调平脚')
group('14  线孔盖  |  双侧',color=8)
for i in [-1,1]:
 cyl('Steel',(i*622,299,750),24,2,n=48)
 cyl('Rubber',(i*622,299,751),20,1.7,n=48)
 box('Al',(i*622,304,752),(26,14,2),.86)
finish('双侧线孔盖')
C=master.children[0];G=next(o for o in C.objects if o.type=='EMPTY')
box('Ink',(469,-309,684),(269,12,51),3);finish('桌前铭牌')
plate('id',469,-315.1,684,217,47)
# independent strip
group('02  独立供电  |  可拆式六位插板',(-688,0,585.5),2)
G.rotation_euler.z=-pi/2
for x in [-213,213]:box('Al',(x,4,27),(18,32,65),3)
box('Graphite',(0,0,0),(482,58,68),6);box('Porcelain',(0,-29,0),(462,6,59),3)
for i in range(6):ac(-191+58*i,-33,0)
box('Carbon',(199,-34,0),(28,4,40),2);box('Red',(199,-37,0),(20,5,33),2);box('OrangeLED',(199,-40,7),(12,1,3))
finish('独立六联插排与电源开关');plate('supply',151,-32.3,0,54,13)
# Stool top and frame
group('03  左工训凳  |  抓取区',(-375,-594,0),8)
box('Porcelain',(0,0,438.9),(380,340,31.8),13)
box('Ash',(0,0,420),(357,318,9),4)
for i in [-1,1]:
 for j in [-1,1]:
  beam('Al',(i*162,j*142,15),(i*141,j*121,423),14)
  beam('Porcelain',(i*161,j*141,47),(i*141,j*121,420),14.5)
  cyl('Rubber',(i*162,j*142,10),19,20,r2=17)
  cyl('Steel',(i*162,j*142,23),16.5,7)
 beam('Porcelain',(i*153,-134,172),(i*153,134,172),10)
 beam('Al',(-154,i*135,142),(154,i*135,142),10)
 box('Porcelain',(i*143,0,403),(32,281,26),4)
 box('Porcelain',(0,121*i,403),(263,29,26),4)
for i in range(-2,3):box('Steel',(i*22,0,454.9),(11,68,.2),.48)
left_seat=finish('左凳  |  380 × 340 × 455 mm')
group('15  右工训凳  |  电脑操作区',(375,-594,0),8)
right_seat=obj('右凳  |  380 × 340 × 455 mm',C,left_seat.data.copy(),G);right_seat.data.name=right_seat.name
# Cabinet, local datum is front at y=0, bottom z=0
group('04  独立控制柜  |  强电 · 弱电 · 信号',(-64,173,750),1)
for x in [-122,122]:
 for y in [20,132]:cyl('Rubber',(x,y,4),10,8)
box('Al',(0,75,270),(310,148,524),5)
box('Coral',(0,0,270),(286,6,520),2)
for i in [-1,1]:
 box('Chrome',(151*i,76,271),(17,155,527),3)
 for yy in [20,50,80,110,140]:box('Steel',(159.5*i,yy,271),(1,5,513))
 for y in [16,134]:screw(i*150,y,535,4)
 for z in [28,512]:
  cyl('Chrome',(i*150,-2,z),4,2,front);cyl('Steel',(i*150,-3.4,z),2,1,front,6)
for i in range(23):box('Steel',(-110+10*i,87,532.2),(4,64,1),.45)
finish('拉丝铝立柱与独立机柜')
plate('panel',0,-3.25,270,284,520)
box('Carbon',(-110,-8,442),(29,14,39),3);box('Graphite',(-110,-16,442),(23,7,31),2,(7,0,0));box('Stop',(-110,-20,450),(13,1.8,4),.4)
for x,m in [(-58,'MintLED'),(-7,'Jade'),(43,'Sky'),(103,'Red')]:
 r=18 if x==103 else 12
 cyl('Caution' if x==103 else 'Chrome',(x,-8,442),r+3,9,front)
 cyl('Carbon',(x,-14,442),r+1,5,front)
 cyl(m,(x,-21,442),r,11,front);cyl(m,(x,-27,442),r,2,front,36,r-2)
box('Ink',(0,-7,319),(202,15,102),5)
box('Al',(0,-16,319),(195,5,95),2)
box('Carbon',(0,-19,319),(187,3,90),1)
finish('独立启停、复位、急停与状态屏')
plate('hmi',0,-20.65,319,180,85,e=.62)
for x in (-93,-37,19):ac(x,-7,202,.83)
for x in [71,97]:
 box('Carbon',(x,-9,202),(22,10,36),2);box('Pearl',(x,-15,202),(15,5,28),2);box('Coral',(x,-17.8,209),(10,1,4))
finish('强电  |  交流接口区')
for x in (-86,0,86):
 for i in (-1,1):
  cyl('Carbon' if i<0 else 'Red',(x+i*13,-11,127),9,15,front);cyl('Gold',(x+i*13,-19,127),5,2,front);cyl('Carbon',(x+i*13,-20.3,127),3,1,front)
finish('弱电  |  分组直流接线柱')
for x in [-105,-79]:
 for z in [46,60]:
  box('Al',(x,-7,z),(18,7,10),1);box('Carbon',(x,-11,z),(15,1,6));box('Sky',(x,-11.6,z+1),(12,.5,2))
for x in (-43,-13):rj45(x,-9,53)
for i in range(10):
 box('PCB',(22+10*i,-9,53),(9.6,12,18),.8);cyl('Chrome',(22+10*i,-16,55),3,1,front,12);box('Ink',(22+10*i,-16,48),(6,1,4))
finish('信号  |  USB、网络和可插拔端子')
# Screen, usable area 528 x 297
group('05  可移动显示器  |  23.85 英寸',(404,128,750),5)
G.rotation_euler.z=radians(-17)
box('Graphite',(0,4,7),(252,174,14),6);box('Steel',(0,41,113),(42,36,201),5)
box('Ink',(0,36,256),(119,49,132),8)
box('Graphite',(0,16,270),(549,28,326),9)
box('Carbon',(0,1,271),(544,7,320),3)
box('Steel',(0,-3,115),(540,3,10),1)
box('MintLED',(242,-5,115),(8,1.5,1.6))
finish('便携屏幕与可拆底座')
plate('display',0,-2.65,275,528,297,e=.82)
group('06  键盘与鼠标',(362,-192,750))
box('Graphite',(0,0,7),(370,138,14),6)
for i in range(6):
 for j in range(19):
  if i==0 and 4<=j<=9:continue
  if i==0 and j==3:w=128;u=-57
  else:w=17;u=(j-9)*18.9
  box('Graphite' if i and j!=18 else 'Steel',(u,i*21-52,16),(w,17.5,7),2)
  if i>=1:
   box('Ash',(u-3,i*21-49,19.55),(2.7,.8,.2))
   box('Ash',(u-4,i*21-50.4,19.55),(.7,2.2,.2))
finish('紧凑键盘')
box('Graphite',(245,4,16),(62,103,32),15)
box('Carbon',(245,27,32),(2,43,1));box('Steel',(245,22,33),(9,22,5),2)
finish('无线鼠标',(245,4,0))
# Wired-network appliance
group('07  八口千兆接入  |  Wi-Fi 6',(-390,266,750),4)
box('Graphite',(0,0,24),(248,110,42),5);box('Steel',(0,0,46),(247,109,4),1)
for i in [-1,1]:
 for j in [-1,1]:cyl('Rubber',(i*108,j*39,2),6,4)
 cyl('Carbon',(i*111,45,54),9,14);cyl('Graphite',(i*111,45,125),6,132,r2=4)
for i in range(8):rj45(-88+25*i,-56,24)
for j in range(16):box('Carbon',(-78+j*10,24,48.2),(4,28,.5))
finish('八个 RJ45 接口与双天线')
plate('wifi',0,-19,48.5,119,26,top=True)
# Overhead rail: dual rear uprights, open front for access.
group('08  视觉框架  |  伸臂式铝型材支架',(0,0,750),6)
def profile(p,axis,l,w=32):
 d=[w]*3;d[axis]=l;box('Al',p,d,1.55)
 for j in range(3):
  if j==axis:continue
  k=3-j-axis
  for sign in [-1,1]:
   u=list(p);u[j]+=sign*w/2
   dim=[w]*3;dim[axis]=l-1;dim[j]=.44;dim[k]=5
   box('Steel',u,dim,.1)
   for side1 in [-1,1]:
    v=u.copy();v[k]+=side1*6;dim[k]=1.65;box('Chrome',v,dim,.12)
for x in [-705,-267]:
 box('Steel',(x,137,6),(73,81,12),3)
 for i in [-1,1]:
  for j in [-1,1]:screw(x+i*27,137+j*29,12.5,3.6)
 profile((x,137,386),2,748)
 profile((x,-29,776),1,364)
 box('Graphite',(x,-213,776),(32,5,32),1.5)
 box('Ink',(x,137,743),(38,38,30),2)
 beam('Al',(x,120,606),(x,-33,761),20,19,2)
 for y,z in [(122,608),(-32,760),(137,740)]:
  cyl('Steel',(x,y,z),9,36,side)
  for j in [-1,1]:cyl('Chrome',(x+j*19,y,z),5.5,3,side,6)
for y in [-195,137]:profile((-486,y,776),0,406)
for x in [-705,-267]:
 for y in [-195,137]:
  box('Graphite',(x,y,793),(33,33,3),1)
  for j in [-1,1]:screw(x+j*8,y,795,3)
finish('双立柱、角撑及上框')
profile((-565,-29,776),1,300,24)
for y in [116,-175]:
 box('Steel',(-565,y,793),(42,42,4),1.5)
 for x in [-576,-554]:screw(x,y,796)
box('Ink',(-565,57,757),(72,52,16),2.8);box('Steel',(-565,57,784),(69,50,18),2)
for x in [-591,-539]:screw(x,57,794,3)
finish('可调相机滑轨',(-565,57,776))
group('09  取放练习区  |  独立标定板',(-453,-123,750),4)
box('Ash',(0,0,5),(390,329,10),4)
box('Pearl',(0,0,11),(382,321,5),2)
box('Ink',(0,0,14),(310,237,2),.9)
box('WhiteLED',(0,0,15.2),(302,229,.9),.3)
for i in [-1,1]:
 for j in [-1,1]:screw(i*174,j*143,13.8)
for i in range(18):box('Steel',(-136+i*16,-137,13.61),(1,9 if i%3==0 else 5,.2))
finish('抓取垫与定位尺')
for x,y,m,n,a in [(-81,33,'Red',48,'圆形'),(81,33,'Sky',6,'六角形'),(0,-50,'Jade',4,'方形')]:
 cyl(m,(x,y,24.6),26,18,n=n)
 finish(a+'色块',(x,y,15.6))
# microphone array
group('10  语音交互  |  四麦克风环阵',(-29,-67,750),6)
cyl('Rubber',(0,0,3),52,6,n=60);cyl('Graphite',(0,0,13),52,17,n=60,r2=50);cyl('MintLED',(0,0,22),50,2,n=60);cyl('Ink',(0,0,25),50,5,n=60,r2=48)
for j in range(4):
 x=34*cos(j*pi/2);y=34*sin(j*pi/2)
 cyl('Al',(x,y,28),5,1.8);cyl('Carbon',(x,y,29),3,1.5)
for i in range(1,6):
 for j in range(8*i):cyl('Carbon',(i*4*cos(2*pi*j/(8*i)),i*4*sin(2*pi*j/(8*i)),27.6),.85,.55,n=8)
finish('四麦阵列  |  拾音孔与指示环')
# Original equipment sources
def imported(path):
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.gltf(filepath=str(P.parent/'equipment'/path))
 obs=list(b.context.selected_objects);b.context.view_layer.update()
 meshes=[o for o in obs if o.type=='MESH']
 for o in meshes:
  mat=o.matrix_world.copy();o.parent=None;o.matrix_world=mat
  for cc in list(o.users_collection):cc.objects.unlink(o)
  C.objects.link(o)
 for o in obs:
  if o.type!='MESH':D.objects.remove(o,do_unlink=True)
 return meshes
# Suspended bay between the two seats. Front beam and rear underside fixings.
group('16  桌下主机仓  |  中置通风吊架',(0,-106,0),8)
G['净宽 mm']=160
G['承托面离地 mm']=182
for i in [-1,1]:
 x=i*84
 box('Porcelain',(x,0,648),(28,399,22),2)
 box('Porcelain',(x,169,684),(24,28,54),2)
 box('Porcelain',(x,169,711),(58,56,8),2)
 for j in [-1,1]:
  cyl('Steel',(x+20*j,169,705),4.5,4,n=16)
  cyl('Carbon',(x+20*j,169,702.8),2,.65,n=6)
 for y in [-175,169]:
  cyl('Steel',(x,y,635.5),6,3,n=24);cyl('Carbon',(x,y,633.8),3.2,1,n=6)
finish('吊仓  |  前横梁安装轨与后吊座')
# Open-sided folded steel shell, with full-height corner returns and through slots
for i in [-1,1]:
 x=84*i
 for j in [-1,1]:
  box('Porcelain',(x,j*178,407.5),(8,44,459),2.5)
  box('Porcelain',(x,j*152,407.5),(6,8,459),1.4)
  for z in [202,612]:
   cyl('Al',(i*88.8,j*178,z),6,2,side)
   cyl('Steel',(i*90,j*178,z),3,1,side,6)
 for z in [197,616]:
  box('Porcelain',(x,0,z),(8,296,38),2)
 for j in range(-6,7):
  box('Porcelain',(x,22*j,238),(6,11,50),1.6)
 box('Porcelain',(x,0,265),(8,296,14),2)
 for j in [-1,1]:
  box('Rubber',(i*77,j*158,312),(6,24,52),2)
finish('吊仓  |  双侧折边立柱与镂空护板')
box('Porcelain',(0,0,168),(176,400,20),4)
box('Steel',(0,0,179),(156,388,2),.8)
for x in [-41,41]:
 box('Rubber',(x,0,181),(34,360,2),.9)
box('Porcelain',(0,191,193),(160,8,34),2)
box('Rubber',(0,185,194),(136,4,24),1)
for i in [-1,1]:box('Porcelain',(i*74,-189,193),(12,22,30),1.5)
finish('吊仓  |  托盘、减振条与后限位')
box('Porcelain',(0,-205,191),(176,10,26),2.7)
box('Rubber',(0,-193.5,193),(133,13,18),1.3)
for i in [-1,1]:
 cyl('Steel',(i*74,-211,191),7,3,front)
 cyl('Chrome',(i*74,-214,191),5,3,front,12)
 cyl('Graphite',(i*74,-215.8,191),2.5,.7,front,6)
finish('吊仓  |  可拆前挡条', (0,-205,191))
# Upright small form factor enclosure. Local origin is the center of the footprint.
group('11  台式主机  |  GeForce RTX 5060',(0,-106,182),4)
G['外观示意尺寸 mm']='120 × 360 × 385'
mat('Basalt','30363e',.56,.31);mat('Satin','4a515a',.54,.27);mat('Onyx','161a20',.26,.39)
for i in [-1,1]:
 for j in [-1,1]:
  box('Rubber',(i*41,j*144,5),(21,42,10),3)
box('Onyx',(0,5,194),(116,344,368),5)
box('Basalt',(0,6,381),(118,344,8),3)
box('Basalt',(0,6,13),(118,344,6),2)
for i in [-1,1]:
 box('Satin',(i*58.5,5,196.5),(3,341,360),1.4)
 for y in [-154,164]:
  for z in [30,363]:
   cyl('Steel',(i*59.9,y,z),3,.2,side,16)
   cyl('Carbon',(i*59.96,y,z),1.6,.08,side,6)
finish('主机  |  钢制外壳与减振脚垫')
# Axial air slots on side panels and lid
for i in [-1,1]:
 for j in range(36):
  for k in range(3):
   box('Carbon',(i*59.95,7+(j-17.5)*7,235+42*k),(.3,3.1,35),.12)
 for j in range(15):
  for k in range(2):
   box('Onyx',(i*59.95,58+j*6,58+k*27),(.3,2.6,22),.12)
for j in range(46):
 for i in [-1,1]:box('Carbon',(i*23,8+(j-22.5)*6,385),(39,3,.35),.15)
finish('主机  |  顶盖及双侧通风格栅')
box('Basalt',(0,-171,197.5),(120,14,375),5)
box('Carbon',(0,-177.7,169),(109,1.4,230),.65)
for i in range(22):
 box('Satin',(-50.4+i*4.8,-178.85,169),(2.25,2.3,227),.95)
box('Onyx',(0,-177,349),(106,3,47),1.4)
cyl('Steel',(34,-178.8,349),10,1.3,front,48)
cyl('MintLED',(34,-179.4,349),8,.6,front,48)
cyl('Onyx',(34,-179.72,349),6.95,.56,front,48)
cyl('Chrome',(9,-179,349),3.6,1.2,front);cyl('Carbon',(9,-179.7,349),2,.4,front)
for x in (-37,-16):
 box('Al',(x,-179,349),(15,1.2,7.5),.5);box('Carbon',(x,-179.64,349),(13,.6,6),.25)
 box('Sky',(x,-179.75,350.25),(11.5,.5,2),.2)
box('Onyx',(0,-178.3,304),(97,1,30),.45)
box('MintLED',(0,-178,32),(19,.5,1.4),.2)
finish('主机  |  进风面板、电源键、音频及 USB')
plate('pc5060',0,-178.92,304,94,28,e=.12)
# Rear I/O shield, expansion bracket and power inlet
box('Onyx',(0,177,192),(106,3,347),1.3)
box('Steel',(-26,178.5,272),(43,1,163),.4)
for k in range(4):
 for i in [-1,1]:
  box('Carbon',(-26+i*8,179.5,210+k*18),(13,1,7),.45)
  box('Sky',(-26+i*8,180,211+k*18),(11,.5,2))
for k in range(12):box('Carbon',(22,178.6,219+10*k),(39,1,4),.45)
for i in [-1,1]:
 for k in range(2):cyl('Carbon',(-26+9*i,179.4,307+k*21),5,1.2,front)
for k in range(2):
 box('Steel',(0,179,138+19*k),(95,1.5,16),.7)
 for i in [-1,0,1]:box('Carbon',(i*24,179.8,138+19*k),(16,.4,6),.17)
box('Carbon',(-24,179,62),(32,2,24),1)
for i in [-1,0,1]:box('Al',(-24+8*i,180,60+5*(i==0)),(2,.5,6))
for j in range(9):box('Carbon',(20,178.6,36+j*7),(45,1,3))
finish('主机  |  后置接口与显卡挡板')
group('12  Intel RealSense D435i  |  顶置双轴云台',(-565,57,1499),6)
cyl('Ink',(0,0,-11),25,22)
cyl('Jade',(0,0,-23.5),24,3)
finish('横梁下挂座')
box('Graphite',(0,0,-33),(124,30,16),3)
for sign in [-1,1]:
 box('Graphite',(sign*56,0,-56),(12,28,60),4)
 cyl('Steel',(sign*60,0,-74),10,18,side)
 cyl('Al',(sign*50,0,-74),5,12,side)
pan=finish('偏航轴  |  Pan',(0,0,-25));pan.rotation_euler.z=radians(31.8)
plate('vision',0,-15.1,-8,66,14,parent=pan)
tilt=obj('俯仰轴  |  Tilt',C,None,pan,(0,0,-49));tilt.rotation_euler.x=radians(72.2)
for o in imported('cameras/intel_realsense_d435i.glb'):
 o.parent=tilt;o.location.y-=.0125
 if "optics" in o.name:o.data.materials[0]=M["Glass"]
# Dark cover lens on the separate camera window.
box('Carbon',(0,-12.8,0),(64.8,.75,18.8),.34)
for xx in [-32.4,32.4]:cyl('Carbon',(xx,-12.8,0),9.4,.75,front,40)
for xx,rr in [(-32.5,4.9),(-18,3.3),(-7,3.2),(17.5,5),(32.5,4.6)]:
 cyl('Steel',(xx,-13.22,0),rr,.34,front)
 cyl('Glass',(xx,-13.47,0),rr-.6,.22,front)
 cyl('Glare',(xx,-13.64,0),rr*.5,.2,front)
 cyl('Ash',(xx-.8,-13.8,1.1),.42,.22,front,12)
finish('深度相机  |  光学面罩',parent=tilt)
# PiPER. Repose rigid visual links about their URDF joint centers.
group('13  松灵 PiPER  |  六轴机械臂',(-533,119,750),2)
box('Al',(0,0,7),(141,136,14),4);box('Graphite',(0,0,16),(115,110,4),1.6)
for i in [-1,1]:
 for j in [-1,1]:screw(i*59,j*56,14.7,4.3)
finish('快拆底座')
plate('piper',0,-68.2,7,57,12)
arm=imported('arms/agilex_piper.glb')
def Ry(p,angle):
 v=Vector(p);return Matrix.Translation(v)@Matrix.Rotation(radians(angle),4,'Y')@Matrix.Translation(-v)
tf=Matrix.Translation((0,0,.018))@Matrix.Rotation(radians(-42),4,'Z')
a2=Ry((0,0,.123),82);a3=Ry((-.28240,0,.16162),-44);a5=Ry((-.03452,0,.20536),43)
for o in arm:
 k=0 if 'base' in o.name else int(o.name.split('link')[1][0])
 me=o.data;me.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
 # The converted DAE contains a few isolated helper triangles outside the metal parts.
 bm=bmesh.new();bm.from_mesh(me)
 bad=[v for v in bm.verts if (k==0 and (v.co.z<-.0002 or v.co.x>.055)) or (k==1 and v.co.y<-.055) or (k in [4,5] and v.co.z>.255) or (k==8 and v.co.z>.26)]
 if bad:bmesh.ops.delete(bm,geom=bad,context='VERTS')
 bm.to_mesh(me);bm.free();me.update()
 tr=tf.copy()
 if k>=2:tr=tr@a2
 if k>=3:tr=tr@a3
 if k>=5:tr=tr@a5
 if k>=7:tr=tr@Matrix.Translation((0,(-.017 if k==7 else .017),0))
 o.parent=G;o.matrix_basis=tr;o.data.materials[0]=M['Pearl' if k in [2,3,4,5] else ('Graphite' if k in [0,1,6] else 'Carbon')]
# Archive
b.context.view_layer.update()
b.ops.object.select_all(action='DESELECT');b.context.view_layer.objects.active=None
D.orphans_purge(do_recursive=True)
for scr in D.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
   v=sp.region_3d;v.view_perspective='ORTHO';v.view_rotation=Vector((.43,1,-.52)).to_track_quat('-Z','Y');v.view_distance=2.;v.view_location=(0,-.15,.72);sp.clip_start=.001
master.asset_mark();master.use_fake_user=True;master.asset_data.description='1500 × 700 × 750 mm  |  1 桌 2 凳  |  可拆模块'
s.render.filepath='//'
def bounds(obs):
 ar=[]
 for o in obs:
  if o.type!='MESH':continue
  a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);T=np.array(o.matrix_world);ar.append(a.reshape(-1,3)@T[:3,:3].T+T[:3,3])
 v=np.vstack(ar);return np.round(np.array([v.min(0),v.max(0),np.ptp(v,0)])*1000,3).tolist()
report={c.name:bounds(c.objects) for c in master.children}
for o in s.objects:
 if o.name.startswith(('piper_','d435i')):report[o.name]=bounds([o])
print('BOUNDS',report,flush=True)
(P/'measurements.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
b.ops.wm.save_as_mainfile(filepath=str(P/'ai_workstation.blend'),compress=True,relative_remap=False)
if '--glb' in sys.argv:b.ops.export_scene.gltf(filepath=str(P/'ai_workstation.glb'),export_format='GLB',export_yup=True,export_animations=False,export_lights=False,export_cameras=False)
