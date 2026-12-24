# the wall of Valles Marineris: spurs and gullies, beds that stand and beds that do not, aprons of fallen rock
import numpy as np,cv2
W,NH,PX=4096,512,8;H0=-4.;r=np.random.default_rng(41);hs=(H0+(np.arange(NH)+.5)/PX).astype(np.float32);h=hs[:,None]
def nz(seed,b,lo,hi,ax=1.):
    q=np.random.default_rng(seed);kx=np.fft.fftfreq(W)*W/512;ky=np.fft.fftfreq(NH)*NH/64*ax;k=np.hypot(*np.meshgrid(kx,ky));a=np.where((k>=lo)&(k<=hi),1/np.maximum(k,.002)**b,0);f=np.real(np.fft.ifft2(np.fft.fft2(q.standard_normal((NH,W)))*a));return ((f-f.mean())/f.std()).astype(np.float32)
CH=np.zeros((NH,3*W),np.uint8);M=[];BIG=np.zeros_like(CH)
def grow(x,y,dirn,lvl,top):   # a gully, from its mouth up; it forks as it climbs
    pts=[(x,y)];nxt=y+r.uniform(4,11)
    while y<top:
        dirn=dirn*.93+r.normal(0,.085);x+=dirn*.8;y+=.8;pts.append((x,y))
        if y>nxt and lvl<4:
            sd=r.choice([-1,1]);grow(x,y,dirn+sd*r.uniform(.45,.95),lvl+1,min(54,y+r.uniform(9,30)));dirn-=sd*r.uniform(.1,.35);nxt=y+r.uniform(4,11)
    for off in(0,W,2*W):
        q=np.array([[a*PX+off,(b-H0)*PX] for a,b in pts],np.float32);cv2.polylines(CH,[np.round(q*8).astype(np.int32)],False,255,1,cv2.LINE_8,3)
        if lvl==0:cv2.polylines(BIG,[np.round(q*8).astype(np.int32)],False,255,1,cv2.LINE_8,3)
x=0
while x<500:
    M.append(x);grow(x,1.,r.normal(0,.1),0,r.uniform(44,54));g=r.uniform(20,44)
    for _ in range(int(g/9)):grow(x+r.uniform(5,g-5),r.uniform(9,30),r.normal(0,.12),2,r.uniform(34,54))     # smaller ones, let into the faces of the spurs
    x+=g
def dist(m):return (cv2.distanceTransform(255-m,cv2.DIST_L2,5)/PX)[:,W:2*W]
d=dist(CH);b=dist(BIG)
wx=(nz(1,1.6,.01,.4)*.9)
def warp(a):
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(NH,dtype=np.float32));return cv2.remap(np.hstack([a[:,-64:],a,a[:,:64]]).astype(np.float32),X+64+wx*PX*.6,np.clip(Y+nz(2,1.6,.01,.4)*PX*.5,0,NH-1),cv2.INTER_LINEAR)
d=warp(d);b=warp(b)
k=np.clip(h/53,0,1)
P=4.6*(1-np.exp(-d/3.4))+5.2*(1-np.exp(-b/11.))*(1-.3*k)              # how far the rock stands out between the gullies
P=P*(.35+.65*np.clip((h-2)/16,0,1))
sm=nz(9,1.5,.002,.03);q=h+1.3*sm
bed=np.sin(q*.47+1.1)*.55+.35*np.sin(q*1.31+.4)+.22*np.sin(q*2.9+2);bed=np.clip(bed,-1,1)
# a hard bed holds a face: it stands out, and under it the soft one has gone back
cliff=np.clip(np.sin(q*.47+1.1)*2.2,-1,1)*.42+np.clip(np.sin(q*1.31+.4)*1.6,-1,1)*.20+np.sin(q*4.3+sm*2)*.06
crisp=np.clip(P/4.5,0,1);up=np.clip((h-3-2*sm)/9,0,1)
P+=cliff*up*(.35+.65*crisp)*(1+.45*nz(3,1.0,.02,.4))
cap=np.clip((h-45.5+.8*sm)/2.0,0,1);P+=cap*np.clip(d/2.2,0,1)*.9     # the caprock
P+=nz(4,1.35,.05,3.5,.6)*.24*up*(.5+crisp)+nz(6,.9,.6,3.9)*.045*up
# what fell: a fan below every gully mouth, all of it lying at the one angle
fan=np.full((NH,W),-9,np.float32);xs=np.arange(W)/PX
for m in M:
    for off in(-512,0,512):
        dx=xs-(m+off)-.0;rad=np.hypot(dx[None],np.maximum(h,0)*0+0);hh=r.uniform(14,23);fan=np.maximum(fan,(hh-h-(np.sqrt((dx*.46)**2+9)-3)[None])*.62)
ap=(11+2.2*nz(12,1.6,.005,.06)-h)*.55;fan=.5*(fan+ap+np.sqrt((fan-ap)**2+1.2));fan=np.minimum(fan,6.8)+nz(5,1.0,.15,3.9)*.07+nz(7,1.6,.01,.15)*.25
tal=1/(1+np.exp(-(fan-P)/.12));P=np.maximum(P,fan)
tal=np.maximum(tal,1-np.clip((h-1.5)/4,0,1)).astype(np.float32)
R=10.-P;lo=np.percentile(R[(hs>8)&(hs<50)],.05);R=np.maximum(R-lo,-.4);R=np.where(R>7.5,7.5+(R-7.5)*.4,R).astype(np.float32)
i=np.searchsorted(hs,53.);R[i:]=R[i];
np.savez('wall.npz',D=R,bed=bed.astype(np.float32),tal=tal,h=hs);print(np.percentile(R,[0,5,25,50,75,95,100]),len(M))
p=.125;gy,gx=np.gradient(R,p);n=np.stack([gx,gy,np.ones_like(R)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([.7,.5,.5]);L/=np.linalg.norm(L)
cv2.imwrite('w.png',(np.clip((n*L).sum(-1),0,1)[::-1][:,:2048]*255).astype(np.uint8))
