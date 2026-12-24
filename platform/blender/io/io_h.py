# Io, close to: a world with no craters, because it keeps repaving itself. sheets of sulphur and ash eaten back at their edges, frost in the low places
import numpy as np,cv2
from scipy.spatial import cKDTree
N,S=1024,96.;y,x=np.mgrid[0:N,0:N]*(S/N)
def nz(seed,b,lo,hi,ang=0,st=1.):
    q=np.random.default_rng(seed);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);c,s=np.cos(ang),np.sin(ang);kk=np.hypot(kx*c+ky*s,(ky*c-kx*s)*st);a=np.where((kk>=lo)&(kk<=hi),1/np.maximum(kk,.5)**b,0);f=np.real(np.fft.ifft2(np.fft.fft2(q.standard_normal((N,N)))*a));return ((f-f.mean())/f.std()).astype(np.float32)
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def cells(n,seed,wa,w):
    r=np.random.default_rng(seed);p=r.uniform(0,S,(n,2));t=cKDTree(p,boxsize=S);w1,w2=nz(seed+1,1.7,2,w),nz(seed+2,1.7,2,w);q=np.stack([(x+w1*wa)%S,(y+w2*wa)%S],-1).reshape(-1,2);d,i=t.query(q,k=2,workers=-1);P=p[i];v=P[:,1]-P[:,0];v=(v+S/2)%S-S/2;L=np.linalg.norm(v,axis=1);m=(q-P[:,0]+S/2)%S-S/2;e=L/2-(m*v).sum(1)/L
    return e.reshape(N,N).astype(np.float32),i[:,0].reshape(N,N),m.reshape(N,N,2),r
# ---- the plains
f=nz(1,1.85,1,30)*1.05+nz(2,1.3,14,110)*.05
st=np.floor(f);u=f-st;ter=(st+sm(u,.0,.085+.05*np.clip(nz(3,1.6,2,20),-1,1)))*.52
h=ter+nz(4,2.0,2,14)*.10
hollow=sm(u,.55,.12)*sm(nz(5,1.8,2,16),-.7,.5)                                      # below each step, where frost lies
rip=np.abs(np.sin(2*np.pi*(5*x+17*y)/S+2.6*nz(6,2.0,2,9)+.5*nz(7,1.5,8,40)));flat=1-sm(u,.0,.02)*0-(1-sm(u,.10,.25))
h+=(1-rip)**1.6*.16*sm(nz(8,1.8,2,10),-.4,.7)*np.clip(flat,0,1)
r=np.random.default_rng(12)
for k in range(46):                                                                    # vents, small ones, with their own collars
    cx,cy=r.uniform(0,S,2);R=.35+1.5*r.uniform()**2.5;dx=np.abs(x-cx);dx=np.minimum(dx,S-dx);dy=np.abs(y-cy);dy=np.minimum(dy,S-dy);d=np.hypot(dx,dy*1.15)/R;h+=np.where(d<3,(-.55*np.exp(-(d*1.25)**4)+.24*np.exp(-((d-1.15)/.45)**2))*R*.55,0)
h+=nz(9,1.15,60,480)*.016+nz(10,1.5,18,110)*.030;h=(h-h.mean()).astype(np.float32)
edge=(1-sm(u,.0,.10))
np.savez('../lava/io.npz',h=h,crack=(edge*.6).astype(np.float32),soil=np.clip(hollow+.35*(1-rip)*flat,0,1).astype(np.float32),plate=(.5+.22*nz(11,1.4,3,60)).astype(np.float32));print('io',h.min(),h.max())
# ---- Loki: a lake of lava with a skin on it. the skin is in plates, the plates grind, and it shows red between them
e,i,m,r=cells(46,31,1.5,40);e2,i2,m2,r2=cells(330,61,.8,60);age=r.uniform(0,1,46)[i].astype(np.float32);brk=sm(nz(71,1.8,2,14),.25,.95)
rope=np.sin((e+.35*nz(72,1.5,6,60))*5.2)*np.exp(-e/2.6)*.085
g=.10*np.exp(-(e/.55)**2)*(e>.16)+rope-.20*(1-sm(e,.05,.26+.10*nz(73,1.4,4,50)))+(age-.5)*.16+nz(74,1.5,10,120)*.028+nz(75,1.1,70,480)*.011
c1=1-sm(e,.02,.24+.13*np.clip(nz(76,1.4,3,40),-1.2,2));c2=(1-sm(e2,.0,.10))*brk;g-=c2*.12;hair=(1-sm(np.abs(nz(77,1.5,4,70)),.0,.05))*sm(nz(78,1.8,2,18),.1,.9)
crack=np.clip(np.maximum(np.maximum(c1,c2*.8),hair*.42),0,1)
np.savez('../lava/loki.npz',h=g.astype(np.float32),crack=crack.astype(np.float32),soil=age,plate=age);print('loki',g.min(),g.max())
a=[]
for n in('io','loki'):
    q=np.load(f'../lava/{n}.npz');gy,gx=np.gradient(q['h'],S/N);n3=np.stack([-gx,-gy,np.ones_like(gx)],-1);n3/=np.linalg.norm(n3,axis=-1,keepdims=True);L=np.array([.8,.25,.45]);L/=np.linalg.norm(L);a.append(np.clip((n3*L).sum(-1),0,1)*(1-.0*q['crack']))
a.append(np.load('../lava/loki.npz')['crack']);cv2.imwrite('g.png',(np.hstack(a)*255).astype(np.uint8))
