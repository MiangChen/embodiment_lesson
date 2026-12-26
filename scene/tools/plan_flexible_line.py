from PIL import Image, ImageFont,ImageDraw
from pathlib import Path
import shutil
R=Path(__file__).resolve().parents[1];W=R/'build/flexible_line';A=R/'assets/flexible_line/previews'
im=Image.new('RGB',(2560,1550),'#F7F9FB')
d=ImageDraw.Draw(im)
navy='#102C44';teal='#007978';grey='#455D70'
def text(x,y,s,pt,fill=navy,anc='lm',din=False):
 font=ImageFont.truetype('/System/Library/Fonts/'+('Supplemental/DIN Alternate Bold.ttf' if din else 'STHeiti Medium.ttc'),pt,index=0 if din else 1)
 d.text((x,y),s,font=font,fill=fill,anchor=anc)
d.rectangle((0,0,2560,170),fill=navy)
text(70,82,'柔性产线    /    5 × 4 米布置对照',61,'white')
text(2480,86,'俯视图     ·     同比例     /     单位 mm',35,'#B4D9E3','rm')
for j,(key,title,sub) in enumerate([('populated_sandbox_5x4','扩展沙盘','沙盘本体占地 20 m²，操作通道另计。'),('zone_5x4','原沙盘与操作通道','沙盘本体 2770 × 1870 mm，居中放置。')]):
 x=126+j*1260
 text(x,265,['20','22'][j],57,teal,din=True);text(x+92,264,title,48)
 text(x,336,sub,34,grey)
 y=470
 img=Image.open(W/(key+'_plan.png')).resize((1096,877),Image.Resampling.LANCZOS)
 im.paste(img,(x,y))
 a=x+48;b=x+1048;t=y+38;u=t+800
 for pos in [a,b]:
  d.line((pos,413,pos,466),fill=grey,width=3);d.line((pos-8,449,pos+8,425),fill=navy,width=4)
 d.line((a,437,b,437),fill=navy,width=2);d.rectangle((x+473,407,x+623,464),fill='#F7F9FB');text(x+548,436,'5000',40,navy,'mm',True)
 for pos in [t,u]:
  d.line((x-53,pos,x-4,pos),fill=grey,width=3);d.line((x-43,pos+9,x-25,pos-9),fill=navy,width=4)
 d.line((x-34,t,x-34,u),fill=navy,width=2);d.rectangle((x-84,y+404,x-2,y+471),fill='#F7F9FB');text(x-44,y+437,'4000',35,navy,'mm',True)
 if j:
  for l,r in [(a,x+271),(x+825,b)]:
   d.line((l,y+438,r,y+438),fill=teal,width=3)
   for i in [l,r]:d.line((i,y+428,i,y+448),fill=teal,width=4)
   text((l+r)//2,y+410,'1115',34,teal,'mm',True)
  for l,r in [(t,y+251),(y+625,u)]:
   d.line((x+548,l,x+548,r),fill=teal,width=3)
   for i in [l,r]:d.line((x+538,i,x+558,i),fill=teal,width=4)
   text(x+567,(l+r)//2,'1065',34,teal,din=True)
 text(x,1436,['台面高 97.5 mm，含设备总高 697 mm。','左右各留 1115 mm，前后各留 1065 mm。'][j],34,navy)
im.save(A/'plan_5x4.png')
shutil.copy2(W/'perspective.png',A/'overview_5x4.png')
