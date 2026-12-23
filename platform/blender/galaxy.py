# a spiral, seen at a slant: arms, dust, a warm middle, and grain that is stars
import numpy as np
from scipy.ndimage import gaussian_filter as G,zoom
from PIL import Image
R=np.random.default_rng(4);N=640
y,x=np.mgrid[-1:1:N*1j,-1:1:N*1j].astype(np.float32);inc=.36
X=x/.92;Y=y/.92/inc;r=np.hypot(X,Y);th=np.arctan2(Y,X)
def nz(k):
    a=R.standard_normal((k+3,k+3));o=zoom(a,N/(k),order=3)[:N,:N];return o/o.std()
f=nz(10)*.5+nz(26)*.35+nz(60)*.25
arm=0
for m,w in((0,1),(np.pi,1),(1.7,.45),(4.9,.4)):
    d=(th-m-np.log(np.maximum(r,.02))*3.3+f*.16+np.pi)%(2*np.pi)-np.pi;arm=arm+w*np.exp(-(d/.42)**2)
disk=np.exp(-r*3.4)
dust=0
for m in(0,np.pi):
    d=(th-m-.30-np.log(np.maximum(r,.02))*3.3+f*.10+np.pi)%(2*np.pi)-np.pi;dust=dust+np.exp(-(d/.13)**2)
clump=np.clip(1+.55*nz(90)+.45*nz(180),0,4)
L=disk*(.22+arm*.95*(.55+.45*clump))*np.exp(-dust*1.3*np.clip((r-.06)*6,0,1))
b=np.exp(-(np.hypot(x,y/.62)/.105)**1.1)*1.1
im=np.stack([L*.80+b*1.0,L*.90+b*.84,L*1.12+b*.62],-1)
# stars in it
S=np.zeros((N,N));p=(L/L.sum()).ravel();S.ravel()[:]=np.bincount(R.choice(N*N,5200,p=p),minlength=N*N)
kn=np.zeros((N,N));pk=np.clip(L*arm,0,None)**1.4;kn.ravel()[:]=np.bincount(R.choice(N*N,260,p=(pk/pk.sum()).ravel()),minlength=N*N)
im+=G(S,.55)[...,None]*np.array([.34,.38,.46]);im+=G(kn,1.1)[...,None]*np.array([1.0,1.2,1.7])*1.1
im=im*(np.clip((1.0-np.hypot(x,y/.62))/.30,0,1)**1.5*np.clip((1.12-r+f*.05)/.5,0,1)+0)[...,None] if True else 1
im=np.clip(im*.95,0,1)**.5
Image.fromarray((im*255).astype(np.uint8)).save('site/machines/galaxy.webp',quality=88,method=6);Image.fromarray((im*255).astype(np.uint8)).save('gal.jpg')
