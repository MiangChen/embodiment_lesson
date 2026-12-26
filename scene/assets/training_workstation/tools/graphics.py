from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]/'materials'
P.mkdir(exist_ok=True)
white='#f6fbff';grey='#8ba8bc';mint='#40e0ca';navy='#0c1929';blue='#56abff';amber='#ffb55c';red='#ae2030'
def start(w,h,bg):
 global im,d
 im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
def txt(x,y,s,size,fill=white,style=0,anchor='lm'):
 f=ImageFont.truetype(['/System/Library/Fonts/STHeiti Medium.ttc','/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf','/System/Library/Fonts/Supplemental/Courier New Bold.ttf'][style],size,index=1 if style==0 else 0)
 d.text((x,y),s,font=f,fill=fill,anchor=anchor)
def save(n):im.save(P/(n+'.png'))
def line(x,y,u,v,c,w=2):d.line((x,y,u,v),fill=c,width=w)
def rect(x,y,u,v,c,r=0):d.rounded_rectangle((x,y,u,v),r,fill=c)
def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
start(1920,1080,navy)
rect(0,0,1920,104,'#152c40')
for i in range(3):rect(44+16*i,33,53+16*i,73,mint if i!=1 else white)
txt(116,53,'机器视觉  /  目标抓取',43)
txt(630,56,'ROBOTICS   LAB     /     VISION    +    MOTION',28,grey,1)
dot(1675,54,10,mint);txt(1704,54,'教学演示',33)
for x1,y1,x2,y2 in [(38,136,1168,915),(1200,136,1880,519),(1200,542,1880,915)]:rect(x1,y1,x2,y2,'#162b40',17)
txt(78,193,'工作区俯视',35);txt(1115,193,'D435i   /   RGB-D',30,mint,1,'rm')
rect(77,245,1128,873,'#c7d6e0',10)
for x in range(100,1128,51):line(x,245,x,873,'#abc0ce',1)
for y in range(261,873,51):line(77,y,1128,y,'#abc0ce',1)
for x,y,c,k,lab in [(312,465,'#e44440',40,'01    RED'),(837,465,'#2679df',6,'02    BLUE'),(590,675,'#069c76',4,'03    GREEN')]:
 for off,col in [(8,'#889cac'),(0,c)]:
  d.polygon([(x+84*cos((i/k*2+.25)*pi),y+off+84*sin((i/k*2+.25)*pi)) for i in range(k)],fill=col)
 d.rectangle((x-102,y-102,x+102,y+102),outline=navy,width=4);rect(x-102,y-144,x+89,y-102,navy);txt(x-91,y-122,lab,26,white,1)
 line(x-14,y,x+14,y,white,4);line(x,y-14,x,y+14,white,4)
txt(1244,192,'关节位置',35);txt(1834,192,'PiPER    /    6 AXIS',27,grey,1,'rm')
for i,n in enumerate([0,82,-44,0,43,0]):
 y=262+i*42;txt(1243,y,'J'+str(i+1),27,grey,1);rect(1322,y-4,1740,y+4,'#304960');rect(1322,y-4,1531+n*1.75,y+4,mint if i<3 else blue);dot(1531+n*1.75,y,8,white);txt(1832,y,str(n)+'°',27,white,1,'rm')
txt(1244,596,'运动轨迹',35);txt(1834,596,'X   /   Y   /   Z',27,grey,1,'rm')
for i in range(6):line(1244,666+i*37,1836,666+i*37,'#2e435d',2)
for i,c in enumerate([amber,mint,blue]):
 d.line([(1244+j,738+i*16+48*sin(.014*j+i*1.44)+10*cos(.023*j)) for j in range(592)],fill=c,width=5)
for i,s in enumerate(['视觉标定','目标识别','坐标转换','机械臂抓取']):
 x=40+i*467;rect(x,959,x+440,1044,'#1a4054' if i!=1 else '#117f7c',12);txt(x+34,1001,'0'+str(i+1),31,mint,1);txt(x+100,1001,s,33)
save('display')
# Faceplate 284 x 520 mm, xy measured from top left.
start(1136,2080,'#9f172b')
def label(x,y,s,sz=8):txt(x*4,y*4,s,round(sz*4),white,0,'mm')
def rule(y):line(52,y*4,1084,y*4,'#e79097',3)
txt(60,93,'智能机器人工训平台',54);txt(60,168,'ROBOTICS    /    CONTROL   &   I/O',32,'#ffd8c9',1)
rule(57)
for i,s in enumerate(['总电源','运行','启动','复位','急停']):label([32,84,135,185,245][i],119,s)
rule(137);label(142,158,'实时控制与状态监测',9)
rule(275)
for y,title,sub in [(296,'强电输出','AC  220 V'),(375,'弱电输出','DC  5 V     /     12 V     /     24 V'),(451,'信号接口','USB    /    CAN    /    I/O')]:
 txt(61,4*y,title,37);txt(1066,4*y,sub,30,'#ffdad5',1,'rm');rule(y+58)
for x,st in [(56,'5 V'),(142,'12 V'),(228,'24 V')]:txt(x*4,422*4,st,25,white,1,'mm')
save('panel')
start(720,340,'#0b1c30')
txt(28,40,'I/O    MONITOR',31,white,1)
txt(690,40,'DEMO',26,mint,1,'rm')
for i,s in enumerate(['5 V','12 V','24 V']):
 x=28+i*230;rect(x,93,x+203,201,'#16445a',10);txt(x+100,147,s,46,white,1,'mm')
for i in range(16):rect(30+i*42,242,59+i*42,286,mint if i%3==0 else '#41576f',4)
save('hmi')
for n,title,sub in [('id','AI   /   ROBOTICS','MODULAR   WORKSTATION'),('piper','PiPER','6   AXIS'),('vision','Intel  RealSense','D435i   /   RGB-D'),('wifi','LAN   /   8 PORT','GIGABIT     +     WI-FI  6'),('supply','AC   /   220 V','POWER   STRIP')]:
 start(640,144,'#152938');rect(0,0,14,144,mint);txt(38,49,title,49,white,1);txt(40,109,sub,28,mint,1);save(n)

start(940,280,'#10161b')
rect(20,23,45,257,'#86c728')
txt(93,71,'G E F O R C E',75,white,1)
txt(85,183,'RTX 5060',154,white,1)
save('pc5060')
