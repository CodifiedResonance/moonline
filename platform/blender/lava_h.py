# the ground of Venus, before Blender: slabs that cooled, cracked and lifted; and the channel floor, where the last of it ran smooth.
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,map_coordinates
N=1536;S=96.0
y,x=np.mgrid[0:N,0:N]*(S/N)
def wrapn(beta,seed,lo=1,hi=200,ax=1.0):
    r=np.random.default_rng(seed);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);q=np.hypot(kx,ky*ax);a=np.where((q>=lo)&(q<=hi),1/np.maximum(q,1)**beta,0)
    f=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*a));return (f-f.mean())/f.std()
w1,w2=wrapn(2.0,1,2,60),wrapn(2.0,2,2,60)
def cells(n,seed,warp,ax=1.0):
    r=np.random.default_rng(seed);p=r.uniform(0,S,(n,2));t=cKDTree(p,boxsize=S);q=np.stack([(x+w1*warp)%S,(y+w2*warp)%S],-1).reshape(-1,2);d,i=t.query(q,k=2,workers=-1)
    P=p[i];v=P[:,1]-P[:,0];v=(v+S/2)%S-S/2;L=np.linalg.norm(v,axis=1);m=(q-P[:,0]+S/2)%S-S/2;e=(L/2-(m*v).sum(1)/L)     # true distance to the crack
    return e.reshape(N,N),i[:,0].reshape(N,N),m.reshape(N,N,2),r
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
# ---- crust
e1,i1,m1,r=cells(230,11,.55);n=230
off=r.normal(0,1,n);tx=r.normal(0,1,n);ty=r.normal(0,1,n)
low=wrapn(2.2,7,1,14)
h=low*.45+off[i1]*.27+(tx[i1]*m1[...,0]+ty[i1]*m1[...,1])*.045
e2,i2,m2,r2=cells(1500,12,.35);o2=r2.normal(0,1,1500);brk=sm(wrapn(1.8,9,2,20),-.1,.7)                     # in places the slab itself has gone to pieces
h+=brk*(o2[i2]*.10+(r2.normal(0,1,1500)[i2]*m2[...,0]+r2.normal(0,1,1500)[i2]*m2[...,1])*.05)
# thin beds: it came in sheets, and the sheets break back from the edge
lam=wrapn(1.7,15,2,60)*.55+wrapn(1.2,16,20,160)*.12;k=2.2;f=lam*k;st=np.floor(f)+sm(f-np.floor(f),.0,.16);h+=st/k*.95
c1=(1-sm(e1,.03,.30+.10*wrapn(1.2,31,4,60)));c2=(1-sm(e2,.01,.13))*brk
h-=c1*.62+c2*.26;h+=wrapn(1.3,21,30,400)*.012+wrapn(1.6,22,12,120)*.022
soil=low*.40-.34+wrapn(2.0,41,2,30)*.10;ss=sm(soil-h,-.05,.10);h=np.where(soil>h,soil+(h-soil)*.10,h)                 # grit, lying where it can
np.savez('lava/crust.npz',h=h.astype(np.float32),soil=ss.astype(np.float32),plate=(off[i1]*.6+o2[i2]*brk*.5).astype(np.float32),crack=np.maximum(c1,c2).astype(np.float32))
# ---- floor: +y is the way it ran
lob=wrapn(2.1,51,1,7);e3,i3,m3,r3=cells(26,52,2.2);pv=r3.uniform(.6,1.5,26)
arc=(m3[...,0]**2)*.055*pv[i3];ph=(y+arc*1.0+w2*.9)*1.55;ph-=0
# keep the ropes whole across the wrap: use whole numbers of ropes in a tile
kk=2*np.pi*round(S*1.55/(2*np.pi))/S;ph=(y+arc+w2*.8)*kk
rope=(1-np.abs(np.sin(ph/1.0)))**.8;rm=sm(wrapn(1.9,53,1,12),-.4,.8)*sm(e3,.2,1.8)
run=wrapn(1.7,54,3,90,ax=5.0)                                                              # streaked along the channel
g=lob*.20+rope*rm*.17+run*.050+off[i3%230]*.05
e4,i4,m4,r4=cells(90,55,.9);ck=(1-sm(e4,.0,.10))*sm(wrapn(1.6,56,2,16),.0,.8);g-=ck*.22;g+=(r4.normal(0,1,90)[i4])*.035
g-=(1-sm(e3,.0,.5))*.10;g+=wrapn(1.4,57,25,300)*.010
np.savez('lava/flow.npz',h=g.astype(np.float32),soil=sm(-lob-.2,.0,1.0).astype(np.float32),plate=(off[i3%230]*.5+run*.25).astype(np.float32),crack=ck.astype(np.float32))
print(h.min(),h.max(),g.min(),g.max())
