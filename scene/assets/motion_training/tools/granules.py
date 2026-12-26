"""Synthetic pigmented granulated rubber finish with normal map."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
f=Path(__file__).resolve().parents[1]/'materials'
rng=np.random.default_rng(4707);w=1024
sites=rng.random((70400,2))*w
vals=rng.choice(6,size=len(sites),p=[.56,.16,.105,.077,.073,.025])
Y,X=np.mgrid[:w,:w]
d,i=cKDTree(sites,boxsize=w).query(np.column_stack((X.ravel(),Y.ravel())),k=2)
gap=np.exp(-np.square((d[:,1]-d[:,0])/.74)).reshape(w,w)
idx=i[:,0].reshape(w,w)
base=np.asarray([[46,110,89],[44,99,81],[63,124,104],[19,69,54],[93,145,112],[159,191,154]])
rgb=base[vals[idx]]+rng.normal(0,7,len(sites))[idx][...,None]
rgb+=rng.normal(0,3,(w,w))[...,None]-gap[...,None]*13
Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save(f/'rubber.png')
v=gaussian_filter(rng.normal(0,.21,len(sites))[idx]-.34*gap+rng.normal(0,.1,(w,w)),.65,mode='wrap')
a,b=np.gradient(-v);normal=np.stack([b,-a,np.ones_like(a)],axis=2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
Image.fromarray(((normal+1)*127.5).astype('uint8')).save(f/'rubber_n.png')
