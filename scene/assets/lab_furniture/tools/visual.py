from PIL import Image, ImageDraw, ImageFont,ImageFilter
import numpy as np
import os,math
from pathlib import Path
P=Path(__file__).resolve().parents[1];W=Path(os.environ.get('F',P/'build'))
D=P/'materials';M='/System/Library/Fonts/'
def txt(x,y,t,sz,color,style=0,anchor='lm',weight=0):
 f=ImageFont.truetype(M+['STHeiti Medium.ttc','Supplemental/DIN Alternate Bold.ttf','Supplemental/Arial Bold.ttf','Supplemental/Bradley Hand Bold.ttf','Hiragino Sans GB.ttc','Supplemental/Chalkboard.ttc'][style],sz,index=1 if style in [0,4] else 0)
 pen.text((x,y),t,color,font=f,anchor=anchor,stroke_width=weight,stroke_fill=color)
def line(points,c,w=3):pen.line(points,c,width=w,joint='curve')
def dot(x,y,r,c):pen.ellipse((x-r,y-r,x+r,y+r),fill=c)
def save(n):
 im.save(D/(n+'.png'),compress_level=6)
def slide():
 global im,pen
 w,h=3840,2160;yy,xx=np.ogrid[0:h,0:w];ff=np.exp(-(((xx-2970)/1500)**2+((yy-1140)/1400)**2))
 im=Image.fromarray(np.clip(np.stack([10+ff*17,28+ff*70,49+ff*75],axis=2),0,255).astype('uint8'))
 pen=ImageDraw.Draw(im);mint='#5aeed0';white='#f8fcff';silver='#c9eafa'
 for i in range(24):
  for j in range(18):
   x=1645+i*92;y=300+j*94
   dot(x,y,3,'#46889f')
 for rr in [834,740]:
  pen.ellipse((2740-rr,1124-rr,2740+rr,1124+rr),outline='#437f9a',width=3)
 for a in np.arange(0,360,3):
  ang=math.radians(a);line([(2740+r*math.cos(ang),1124+r*math.sin(ang)) for r in [835,848 if a%15 else 869]],'#70b9cb',3)
 im2=Image.open(W/'piper_screen.png').convert('RGBA');im2=im2.crop(im2.getbbox());im2=im2.resize((1688,1618),Image.Resampling.LANCZOS)
 sh=Image.new('RGBA',im2.size,'#030b14');sh.putalpha(im2.getchannel('A').point(lambda v:int(v*.5)))
 im.paste(sh,(1918,365),sh.filter(ImageFilter.GaussianBlur(29)))
 im.paste(im2,(1900,320),im2)
 for i in range(3):line([(160+i*27,132),(160+i*27,216)],white if i==1 else mint,14)
 txt(278,169,'智能机器人实训',65,white,4)
 txt(3670,169,'MACHINE VISION     /     04',54,silver,1,'rm')
 line([(150,284),(1530,284)],'#3d657b',3)
 txt(150,610,'实验  04',80,mint,4);line([(545,618),(875,618)],mint,5)
 txt(132,917,'手眼标定',266,white,4,weight=4)
 txt(148,1198,'从像素坐标到机械臂坐标',89,silver,0)
 for x,label,ind in [(155,'定位目标','01'),(667,'坐标转换','02'),(1179,'验证抓取','03')]:
  txt(x,1680,ind,70,mint,1);txt(x,1795,label,65,white,0)
  line([(x+120,1680),(x+362,1680)],'#5a8b9c',4)
 txt(154,2030,'永康五金技师学院',50,silver,0)
 save('lesson')
def label():
 global im,pen
 im=Image.new('RGB',(1704,128),'#1d252d');pen=ImageDraw.Draw(im)
 for x,t in [(130,'USB-C'),(376,'USB  3.0'),(619,'USB  3.0'),(933,'HDMI  IN'),(1243,'TOUCH'),(1510,'MIC')]:
  txt(x,64,t,55,'#d5dee3',1,'mm')
 save('board_io')
if __name__=='__main__':slide();label()
def lectern():
 global im,pen
 im=Image.new('RGB',(1920,390),'#193045');pen=ImageDraw.Draw(im)
 for i,h in enumerate([159,239,186]):
  x=127+i*55;pen.rounded_rectangle((x,196-h/2,x+34,196+h/2),radius=8,fill=['#43dbcb','#edf5f5','#47a9c5'][i])
 txt(383,136,'永 康 五 金 技 师 学 院',146,'#f1f7fa',4)
 txt(386,288,'“人工智能+”工学一体化学习工作站',78,'#a0c6d5',0)
 save('school')
 im=Image.new('RGB',(1536,520),'#193045');pen=ImageDraw.Draw(im)
 txt(73,76,'讲台控制',55,'#e1edf9',0)
 txt(1446,76,'AV   CONTROL',42,'#8cb4bb',1,'rm')
 for i,st in enumerate(['开关','投屏','切换','音量 −','音量 +']):
  txt(156+i*306,424,st,55,'#f1fbff',4,'mm')
 save('controls')
if __name__=='__main__':lectern()
