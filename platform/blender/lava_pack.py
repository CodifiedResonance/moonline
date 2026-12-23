import cv2,numpy as np,sys
def rd(f):return np.load(f[:-4]+'.npy')[...,None].repeat(2,-1)
for F in sys.argv[1:]:
    z=rd(f'lava/{F}_z.exr')[...,0].astype(np.float32)-5;L=rd(f'lava/{F}_sky.exr')[...,1].astype(np.float32)
    n=z.shape[0];px=96/n
    gx=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*px);gy=-(np.roll(z,-1,0)-np.roll(z,1,0))/(2*px)     # image rows run down; world y runs up
    sky=np.clip(L/.36,0,1.15)
    print(F,z.min(),z.max(),L.min(),np.percentile(L,[5,50,95]),L.max(),'slope',np.percentile(np.abs(gx),[50,95,99]))
    np.savez(f'lava/{F}_p.npz',z=z,sky=sky,gx=gx,gy=gy)
    N=np.stack([-gx,-gy,np.ones_like(z)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    cv2.imwrite(f'lava/{F}_look.jpg',np.clip(np.power(np.clip(sky*(.30+.0*z),0,1),1/2.2)*255,0,255))
def rs(a,n):return cv2.resize(a.astype(np.float32),(n,n),interpolation=cv2.INTER_LINEAR)[::-1]
from PIL import Image
import os
def nz(n,seed,b,lo,hi):
    r=np.random.default_rng(seed);k=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(k,k);q=np.hypot(kx,ky);a=np.where((q>=lo)&(q<=hi),1/np.maximum(q,1)**b,0);f=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*a));return ((f-f.mean())/f.std()).astype(np.float32)
for F in sys.argv[1:]:
    p=np.load(f'lava/{F}_p.npz');g=np.load(f'lava/{F}.npz');z=p['z'];n=z.shape[0];base=rs(g['h'],n);loose=np.clip((z-base-.03)/.10,0,1)
    tone=.45+.20*rs(g['plate'],n)+.10*nz(n,3,1.2,20,600)+.09*nz(n,4,1.8,2,40);tone=np.where(loose>.5,tone+.10*nz(n,5,1.0,60,900)+.03,tone)-.22*rs(g['crack'],n)
    # a worn edge is paler: height above its own surroundings
    ed=z-cv2.GaussianBlur(np.pad(z,32,mode='wrap'),(0,0),6)[32:-32,32:-32];tone+=np.clip(ed*1.1,-.12,.22)
    soil=rs(g['soil'],n)*(1-loose)
    lo,sp=(-1.5,4.4) if F=='crust' else (-.7,1.4)
    A=np.stack([(z-lo)/sp,p['sky']/1.0,tone],-1);B=np.stack([p['gx']/4+.5,p['gy']/4+.5,soil],-1)
    for nm,a,q in(('a',A,84),('b',B,82)):
        im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));im.save(f'site/machines/{F}-{nm}.webp',quality=q,method=6);im.resize((n//2,n//2),Image.BOX).save(f'site/machines/{F}-{nm}-1k.webp',quality=q,method=6)
        print(F,nm,os.path.getsize(f'site/machines/{F}-{nm}.webp')//1024,os.path.getsize(f'site/machines/{F}-{nm}-1k.webp')//1024,'KB')
