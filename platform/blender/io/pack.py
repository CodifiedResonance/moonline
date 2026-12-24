import cv2,numpy as np,os,sys
from PIL import Image
M='/home/claude/moonline/machines/'
def out(nm,a,q):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));im.save(M+nm+'.webp',quality=q,method=6);im.resize((im.width//2,im.height//2),Image.BOX).save(M+nm+'-1k.webp',quality=q,method=6);print(nm,im.size,os.path.getsize(M+nm+'.webp')//1024,os.path.getsize(M+nm+'-1k.webp')//1024,'KB')
a=np.fromfile('io/jup.f32',np.float32).reshape(3,1024,2048).transpose(1,2,0)[::-1].copy();g=np.sqrt(np.clip(a,0,1));w=np.pad(g,((0,0),(64,64),(0,0)),mode='wrap');b1=cv2.GaussianBlur(w,(0,0),2.2)[:,64:-64];b2=cv2.GaussianBlur(w,(0,0),18)[:,64:-64]
g=g+.55*(g-b1)+.40*(b1-b2);m=g.mean(-1,keepdims=True);g=m+(g-m)*1.18;out('jupiter',np.clip((g-.47)*1.16+.47,0,1),88)
rd=lambda f:np.load(f+'.npy').astype(np.float32)[::-1]
for F in('io','loki'):
    z=rd(f'lava/{F}_z')-5;L=rd(f'lava/{F}_sky');n=z.shape[0];px=96/n;c=np.load(f'lava/{F}.npz');rs=lambda a:cv2.resize(a.astype(np.float32),(n,n),interpolation=cv2.INTER_LINEAR)
    gx=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*px);gy=(np.roll(z,-1,0)-np.roll(z,1,0))/(2*px);base=rs(c['h']);loose=np.clip((z-base-.03)/.1,0,1);sky=np.clip(L/.36,0,1.1)/1.1
    print(F,'z',z.min(),z.max(),'slope',np.percentile(np.abs(gx),[50,95,99]))
    r=np.random.default_rng(3).standard_normal((n,n)).astype(np.float32);gr=cv2.GaussianBlur(np.pad(r,8,mode='wrap'),(0,0),1.2)[8:-8,8:-8]
    ed=z-cv2.GaussianBlur(np.pad(z,32,mode='wrap'),(0,0),6)[32:-32,32:-32]
    if F=='io':
        tone=np.clip(.45+.40*(rs(c['plate'])-.5)+np.clip(ed*.9,-.14,.20)-.22*rs(c['crack'])-.10*loose+gr*.14,0,1)
        out('io-a',np.stack([(z+1.75)/3.4,sky,tone],-1)[::-1],85);out('io-b',np.stack([gx/4+.5,gy/4+.5,rs(c['soil'])*(1-loose)],-1)[::-1],83)
    else:
        out('loki-a',np.stack([z/.55*.5+.5,sky,np.clip(rs(c['plate'])*.8+.1+gr*.1,0,1)],-1)[::-1],84);out('loki-b',np.stack([gx/2+.5,gy/2+.5,rs(c['crack'])],-1)[::-1],85)
