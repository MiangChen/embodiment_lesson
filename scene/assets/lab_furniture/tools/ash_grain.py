"""Light ash grain. Source image for our laminate finishes."""
import numpy as np
from scipy.ndimage import gaussian_filter
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
rng=np.random.default_rng(1186);h=1024;w=2048
def noise(y,x):
 a=gaussian_filter(rng.normal(0,1,(h,w)).astype('f'),[y,x],mode='wrap')
 return a/a.std()
Y,X=np.mgrid[0:h,0:w];d=Y*.43+1.2*noise(70,184)+.5*noise(42,175)
grain=1.9*noise(4.5,130)+2.1*noise(1.1,26)+2.35*noise(.33,5.8)+1.6*noise(.1,.5)+.96*np.cos(d)+1.5*noise(15,100)
grain-=3.85*np.maximum(np.sin(d*.78)-.78,0)*5
grain+=1.3*np.sin(d*.38+noise(30,160)*.2)
a=np.clip([215,186,149]+grain[:,:,None]*[.78,.98,1.08],0,255).astype('uint8')
Image.fromarray(a).save(root/'materials'/'ash_grain.png',optimize=True)
