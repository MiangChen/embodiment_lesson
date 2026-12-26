from corridors import *
from PIL import Image,ImageDraw,ImageFont
d=json.loads((F/'room-ok.json').read_text());l=d['layout'];g=geo(l)
w,h=2560,1910
navy='#112b3c';blue='#205676';teal='#007d78';jade='#26b4a0';muted='#537183';grey='#bdcdd1';warm='#e99739';white='#ffffff';red='#b85b35'
im=Image.new('RGB',(w,h),'#f2f6f6');p=ImageDraw.Draw(im)
def txt(x,y,v,sz=36,c=navy,a='lm',en=False):
 font=ImageFont.truetype('/System/Library/Fonts/'+('Supplemental/DIN Alternate Bold.ttf' if en else 'STHeiti Medium.ttc'),sz,index=0 if en else 1)
 p.text((x,y),v,fill=c,font=font,anchor=a)
def line(coords,c=grey,w=3):p.line(coords,c,width=w)
def rect(x,y,xe,ye,c,r=0):p.rounded_rectangle((x,y,xe,ye),radius=r,fill=c)
rect(0,0,w,174,navy);rect(75,50,89,127,jade)
txt(117,87,'双人工训桌 · 三连桌布置与视线',62,white)
txt(w-80,87,'24 桌    /    48 席                     4 排 × 6 桌',44,'#c1e3e4','rm')
sc=91;cx=777;cy=242
def px(x,y):return (round(cx-x*sc),round(cy+(y+15)*sc))
def shape(poly,col,edge=None):
 pts=[px(x,y) for x,y in poly.exterior.coords];p.polygon(pts,fill=col,outline=edge,width=2)
shape(box(-7.5,-15,7.5,1.5),white,grey)
gap=d['clearances']['center']*.5
shape(box(-gap,-14.61,gap,1.5),'#e4f6f3')
shape(box(-2.06,-14.98,2.06,-14.78),navy)
shape(box(-.952,-14.96,.952,-14.79),jade)
txt(cx,321,'南侧   /   86 寸教学屏',32,navy,'mm')
txt(cx,383,'下沿距地 %.2f m'%d['lower_edge'],25,muted,'mm')
for y in range(470,1480,60):line([(cx,y),(cx,y+24)],'#b5e7df',3)
for j,entry in enumerate(g):
 shape(entry[0],navy,white)
 xt,yt=px(*l[j][:2]);txt(xt,yt,'%02d'%(j+1),31,white,'mm',True)
 for i,o in enumerate(entry[1:]):
  k=j*2+i;v=d['1.2']['samples_visible'][k]/187
  c=teal if round(v*100)>=80 else warm if round(v*100)>=50 else red
  x,y=px(*o.centroid.coords[0]);p.ellipse((x-22,y-22,x+22,y+22),fill=c)
  txt(x,y-1,str(round(v*100)),22,white if c!=warm else navy,'mm',True)
for x0,x1,lab in [(5.55,1.05,'三连桌  4.50 m'),(1.05,-1.05,'2.10 m'),(-1.05,-5.55,'三连桌  4.50 m')]:
 a,b0=px(x0,-1.03)[0],px(x1,-1.03)[0]
 line([(a,1490),(a,1530)],teal,3);line([(b0,1490),(b0,1530)],teal,3)
 line([(a,1510),(b0,1510)],teal,3)
 txt((a+b0)/2,1563,lab,28,teal,'mm')
txt(cx,1684,'通往北侧柔性产线沙盘和运动训练区',29,muted,'mm')
txt(cx,1826,'4 排    ×    左右两组    ×    每组 3 桌    ×    每桌 2 席',33,navy,'mm')
txt(152,977,'东',32,muted,'mm');txt(1402,977,'西',32,muted,'mm')
x=1552
stat=d['1.2']
nc=stat['clear_centers']
txt(x,265,'全班正对南侧教学屏',46)
txt(x,333,'每排左、右各拼 3 张桌子，一桌配两张凳子。',30,muted)
txt(x,434,'4 排 × 6 桌',46,navy)
txt(2463,434,'48 个座位',46,navy,'rm')
txt(x,546,'可见屏幕中心',35,navy)
rect(1826,532,2223,560,'#d7e3e6',10);rect(1826,532,1826+397*nc/48,560,teal,10)
txt(2463,546,str(nc)+' / 48',55,teal,'rm',True)
txt(x,643,'眼高 1.20 m 时，有 %d 席看不到屏幕中心。'%(48-nc),29,muted)
line([(x,708),(2467,708)])
txt(x,782,'不同坐姿下的可见范围',43)
txt(x,851,'眼高',31,muted);txt(2030,851,'可见中心',31,muted,'rm');txt(2460,851,'平均可见采样点',31,muted,'rm')
for y0,k in [(930,'1.15'),(1002,'1.2'),(1074,'1.25')]:
 r=d[k];c=teal if k=='1.2' else navy
 txt(x,y0,'%.2f m'%float(k),39,c,'lm',True);txt(2030,y0,str(r['clear_centers'])+' / 48',39,c,'rm',True);txt(2460,y0,'%.1f %%'%r['average'],39,c,'rm',True)
txt(x,1167,'圆点数字表示眼高 1.20 m 时可见的屏幕采样点百分比。',29,muted)
for xx,label,col in [(x,'80% 及以上',teal),(1894,'50% 至 79%',warm),(2263,'不足 50%',red)]:
 rect(xx,1224,xx+28,1252,col,14);txt(xx+43,1237,label,29)
line([(x,1311),(2467,1311)])
txt(x,1381,'桌组尺寸和通道净宽',42)
cg=d['clearances']
for xp,sz0,label in [(x,cg['center'],'中间通道'),(1873,cg['bank_length'],'三连桌总长'),(2227,cg['interrow'],'相邻排桌凳净距')]:
 txt(xp,1479,'%.2f m'%sz0,52,teal,'lm',True);txt(xp,1549,label,28,navy)
txt(x,1659,'每席取屏幕上的 187 个点，检查桌面设备的遮挡。',30,muted)
txt(x,1714,'未模拟师生、走动、反光和文字辨识。建议配合',30,muted)
txt(x,1769,'桌面显示器同步看课件。通道数据仅供布置参考。',30,muted)
im.save(F/'plan24.png');im.thumbnail((1200,975));im.save(F/'p24.png')
