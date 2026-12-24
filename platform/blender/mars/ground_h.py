# the floor of the canyon: wind ripples over old broken bedrock, and stones that have not moved in a long time
import numpy as np,cv2
N,S=1024,96.;r=np.random.default_rng(77);X,Y=np.meshgrid((np.arange(N)+.5)*S/N,(np.arange(N)+.5)*S/N)
def nz(seed,b,lo,hi,ang=0,st=1.):
    q=np.random.default_rng(seed);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);c,s=np.cos(ang),np.sin(ang);kk=np.hypot(kx*c+ky*s,(ky*c-kx*s)*st);a=np.where((kk>=lo)&(kk<=hi),1/np.maximum(kk,.5)**b,0);f=np.real(np.fft.ifft2(np.fft.fft2(q.standard_normal((N,N)))*a));return ((f-f.mean())/f.std()).astype(np.float32)
# bedrock: cracked into blocks, wrapped
pt=r.uniform(0,S,(420,2));d1=np.full((N,N),1e9,np.float32);d2=d1.copy();idx=np.zeros((N,N),np.int32);wx,wy=nz(1,1.8,2,40)*.8,nz(2,1.8,2,40)*.8
for i,(a,b) in enumerate(pt):
    dx=np.abs(X+wx-a);dx=np.minimum(dx,np.abs(S-dx));dy=np.abs(Y+wy-b);dy=np.minimum(dy,np.abs(S-dy));d=np.hypot(dx,dy).astype(np.float32);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));idx=np.where(m,i,idx);d1=np.where(m,d,d1)
edge=d2-d1;tl=r.normal(0,.16,420)[idx].astype(np.float32);crack=np.clip(1-edge/.35,0,1)
rock=.55*np.clip(edge/.5,0,1)**.5+tl+.10*nz(3,1.2,8,300)+.30*nz(4,1.7,2,12)
# sand: ripples all one way, thinning where the rock stands up
w=nz(5,1.9,2,14);ph=(2*np.pi*(9*X+22*Y)/S)+1.5*nz(6,2.0,2,10);sw=np.sin(ph);rip=(np.where(sw>0,sw**1.6,sw*.45))*(.30+.10*nz(7,1.6,2,12))
ph2=2*np.pi*(26*X+71*Y)/S+2.2*nz(8,1.8,2,24);sand=.52+.55*w*.5+rip+.045*np.sin(ph2)*(1+.4*nz(9,1.5,3,20))
k=6.;h=np.log(np.exp(k*rock)+np.exp(k*sand))/k;soil=1/(1+np.exp(-(sand-rock)/.05))
h=(h-h.mean()).astype(np.float32);print(h.min(),h.max(),'bare rock',float((soil<.5).mean()))
import os
np.savez('../lava/mars.npz',h=h+0.,crack=(crack*(1-soil)).astype(np.float32),soil=soil.astype(np.float32),plate=((tl+.5)).astype(np.float32))
gy,gx=np.gradient(h,S/N);n=np.stack([-gx,-gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([.75,.2,.6]);L/=np.linalg.norm(L);cv2.imwrite('g.png',(np.clip((n*L).sum(-1),0,1)*255).astype(np.uint8))
