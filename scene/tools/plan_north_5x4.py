"""Create the north installation sheet from the model's orthographic render."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import shutil
R=Path(__file__).resolve().parents[1];W=R/'build/north_5x4';P=R/'previews'
art=Image.new('RGB',(2540,1780),'#F4F6F8')
ink='#142D43';teal='#006960';muted='#445D73';aqua='#6FE4CD'
d=ImageDraw.Draw(art)
def txt(x,y,title,size,color=ink,anchor='lm',din=False):
 font=ImageFont.truetype('/System/Library/Fonts/'+('Supplemental/DIN Alternate Bold.ttf' if din else 'STHeiti Medium.ttc'),size,index=0 if din else 1)
 d.text((x,y),title,font=font,fill=color,anchor=anchor)
def bar(x1,y1,x2,y2,color=ink,wd=3):
 d.line((x1,y1,x2,y2),fill=color,width=wd)
def dim(x1,y1,x2,y2,caption,dx,dy,color=teal):
 bar(x1,y1,x2,y2,color)
 for x,y in [(x1,y1),(x2,y2)]:
  bar(x-9,y+9,x+9,y-9,color,4)
 txt((x1+x2)/2+dx,(y1+y2)/2+dy,caption,35,color,'mm',True)
def tag(x,y,w,title,col=ink):
 d.rounded_rectangle((x-w/2,y-30,x+w/2,y+30),radius=6,fill=col)
 txt(x,y,title,31,'white','mm')
d.rectangle((0,0,2540,152),fill=ink)
txt(90,78,'机器人调试中心    /    北侧沙盘布置',59,'white')
txt(2452,77,'15 × 30 m     /     平面定位图',37,aqua,'rm')
plan=Image.open(W/'plan.png').convert('RGB')
assert plan.size==(1500,3000)
x=134;y=296
art.paste(plan.resize((690,1380),Image.Resampling.LANCZOS),(x,y))
d.rectangle((x,y,x+689,y+1379),outline=ink,width=2)
d.rectangle((x+80,y+62,x+311,y+246),outline=teal,width=6)
d.rectangle((x+4,y+5,x+684,y+550),outline=teal,width=3)
txt(134,219,'全场定位',39)
txt(824,219,'北 ↑',35,ink,'rm')
dim(x,y-17,x+690,y-17,'15.00',0,-29,ink)
dim(x-22,y,x-22,y+1380,'30.00',-57,0,ink)
txt(x+345,1715,'南侧',30,muted,'mm')
x=947
txt(x,219,'北区放大',39)
txt(x+1500,222,'北侧玻璃幕墙    /    尺寸单位 m',31,muted,'rm')
art.paste(plan.crop((0,0,1500,1200)),(x,y))
d.rectangle((x,y,x+1499,y+1199),outline=ink,width=2)
l=x+175;r=l+500;t=y+135;b=t+400
d.rectangle((l,t,r,b),outline=teal,width=4)
dim(l+271,y+12,l+271,t,'1.23',58,0)
dim(x+1,t+208,l,t+208,'1.75',0,-31)
dim(l,b+52,r,b+52,'5.00',0,32)
dim(r+55,t,r+55,b,'4.00',54,0)
for i in [l,r]:bar(i,b+8,i,b+64,teal,2)
for i in [t,b]:bar(r+8,i,r+66,i,teal,2)
tag((l+r)/2,b+156,266,'柔性产线沙盘',teal)
bar(l+250,b+206,l+250,b+294,teal,6)
d.polygon([(l+235,b+284),(l+265,b+284),(l+250,b+312)],fill=teal)
txt(l+250,b+354,'开口朝场地中央',31,teal,'mm')
tag(x+1240,y+220,284,'台阶训练  /  R1')
tag(x+1150,y+632,460,'沙坑训练  /  Go2、Go2-W')
bar(x,1550,x+1500,1550,'#AFC0C9',2)
txt(x,1609,'沙盘后沿距北侧幕墙框 1.23 m，左侧距西边界 1.75 m。',37,teal)
txt(x,1681,'沙盘底座中心坐标为 (−3.25, 11.65, 0) m，以场地地面中心为原点。',32,muted)
art.save(P/'debug_center_north_5x4_plan.png')
for key in ('north','closer'):
 shutil.copy2(W/(key+'.png'),P/('debug_center_north_5x4_'+('overview' if key=='north' else 'detail')+'.png'))
