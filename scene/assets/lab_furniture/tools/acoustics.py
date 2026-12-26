from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=Path(__file__).resolve().parents[1]/'materials'
M='/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
def mesh():
 y,x=np.ogrid[:2304,:1280];x=x/8-80;y=y/8
 v=np.zeros((2304,1280),dtype='float32')+14.
 for y0,r in [(70,38.1),(191,69.85)]:
  rho=np.hypot(x,y-y0)/r;t=np.arctan2(y-y0,x)
  v+=np.where(rho<1.,np.maximum(0,14+12*np.sin(t)+np.sin(12*rho)*7),0)
  v+=np.where(rho<.87,7+7*np.cos(t-1.15),0)
  v+=np.where(rho<.38,15*np.cos(rho*5)+14*np.sin(t+2)+16,0)
  v+=np.where((rho<1.036)&(rho>1.016),38,0)
 a=2.55;b=a*np.sqrt(3)*.5;i=np.rint(y/b);xx=(x-i*a/2+a/2)%a-a/2;yy=y-i*b
 hole=np.hypot(xx,yy)
 metal=57+np.random.default_rng(4).normal(0,3,hole.shape)+4*np.sin(x/170)
 val=np.where(hole<.94,v*.82,np.where(hole<1.07,metal+22*yy,metal))
 img=np.stack([val*.88,val*.96,val*1.03],axis=2).clip(0,255).astype('uint8')
 Image.fromarray(img).save(P/'perforation.png',compress_level=4)
def io():
 im=Image.new('RGB',(880,1430),'#27313a');d=ImageDraw.Draw(im)
 def text(x,y,s,sz):d.text((8*x,8*y),s,'#e7eff8',font=ImageFont.truetype(M,sz),anchor='mm')
 text(55,13,'CLASSROOM    /    AUDIO',46)
 d.line((54,200,826,200),'#3ecdb2',7)
 for x,t in [(26,'MIC'),(84,'LINE')]:text(x,39,t,41)
 text(55,86,'AUDIO  IN',41)
 text(55,121,'SPEAKER   OUT',41)
 im.save(P/'amplifier.png')
mesh();io()
