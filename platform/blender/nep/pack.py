import numpy as np,os
from PIL import Image
M='/home/claude/moonline/machines/'
a0,b0,h0=np.fromfile('nep/c0.f32',np.float32).reshape(3,1024,1024);a1,b1,h1=np.fromfile('nep/c1.f32',np.float32).reshape(3,1024,1024)
H=h0/np.maximum(a0,.2);r=np.argsort(np.argsort(H.ravel())).reshape(H.shape)/H.size          # by rank: then "cover .6" means six tenths covered
import cv2
r=cv2.GaussianBlur(np.pad(r.astype(np.float32),16,mode='wrap'),(0,0),1.2)[16:-16,16:-16]
g=np.clip((b0/np.maximum(a0,1e-3)-.22)/.50,0,1);im=np.stack([r,g,np.clip(a1*1.15,0,1)],-1)
i=Image.fromarray((im*255+.5).astype(np.uint8));i.save(M+'neptune.webp',quality=86,method=6);i.resize((512,512),Image.BOX).save(M+'neptune-1k.webp',quality=86,method=6)
print([os.path.getsize(M+f)//1024 for f in('neptune.webp','neptune-1k.webp')],'KB')
