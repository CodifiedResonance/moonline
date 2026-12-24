import cv2,numpy as np,os
from PIL import Image
M='/home/claude/moonline/machines/'
def out(nm,a,q,half):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8));im.save(M+nm+'.webp',quality=q,method=6);im.resize((im.width//2,im.height//2),Image.BOX).save(M+nm+'-1k.webp',quality=q,method=6);print(nm,im.size,os.path.getsize(M+nm+'.webp')//1024,os.path.getsize(M+nm+'-1k.webp')//1024,'KB')
g=np.load('mars/wall.npz');D=g['D'];sky=np.load('mars/wall_sky.npy').astype(np.float32)[::-1]      # row 0 is the foot
print('sky',np.percentile(sky,[2,25,50,75,98]))
p=.125;W=np.pad(D,((0,0),(2,2)),mode='wrap');gs=((W[:,3:-1]-W[:,1:-3])/(2*p));gh=np.gradient(D,p,axis=0)
i=np.searchsorted(g['h'],52.4);sky[i:]=sky[i];gs[i:]=gs[i];gh[i:]=gh[i]
ao=np.clip(sky/np.percentile(sky,97),0,1)**.9
out('wall-a',np.stack([(D+.4)/8.6,ao,g['bed']*.5+.5],-1)[::-1],88,1);out('wall-b',np.stack([gs/6+.5,gh/6+.5,g['tal']],-1)[::-1],86,1)
print('slopes',np.percentile(np.abs(gs),[50,90,99]),np.percentile(np.abs(gh),[50,90,99]))
def rd(f):return np.load(f+'.npy').astype(np.float32)
z=rd('lava/mars_z')[::-1]-5;L=rd('lava/mars_sky')[::-1];n=z.shape[0];px=96/n;c=np.load('lava/mars.npz');rs=lambda a:cv2.resize(a.astype(np.float32),(n,n),interpolation=cv2.INTER_LINEAR)
gx=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*px);gy=(np.roll(z,-1,0)-np.roll(z,1,0))/(2*px);base=rs(c['h']);loose=np.clip((z-base-.03)/.1,0,1)
print('z',z.min(),z.max(),np.percentile(np.abs(gx),[50,95,99]))
ed=z-cv2.GaussianBlur(np.pad(z,32,mode='wrap'),(0,0),6)[32:-32,32:-32];tone=np.clip(.42+.35*(rs(c['plate'])-.5)+np.clip(ed*1.1,-.12,.22)-.25*rs(c['crack'])+.05*loose,0,1)
r=np.random.default_rng(3).standard_normal((n,n)).astype(np.float32);tone+=cv2.GaussianBlur(np.pad(r,8,mode='wrap'),(0,0),1.2)[8:-8,8:-8]*.18
out('mars-a',np.stack([(z+1.2)/2.6,np.clip(L/.36,0,1.1)/1.1,tone],-1)[::-1],84,1);out('mars-b',np.stack([gx/4+.5,gy/4+.5,rs(c['soil'])*(1-loose)],-1)[::-1],82,1)
