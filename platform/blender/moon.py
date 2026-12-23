# the Moon, near side. the seas, the great craters and their rays are where they are; between them, craters by the count they really follow.
# heights first, then light: the Sun low from one side, so everything near the edge of night throws its shadow.
import numpy as np,sys,ctypes,subprocess,os
from scipy.ndimage import gaussian_filter as G,zoom,map_coordinates
from PIL import Image
N=int(sys.argv[1]) if len(sys.argv)>1 else 3072
TH=np.radians(88.0)     # azimuthal equal-angle, centred on the face you see: radius 1 = 88 degrees out
R=np.random.default_rng(12)
y,x=np.mgrid[1:-1:N*1j,-1:1:N*1j].astype(np.float32);rr=np.hypot(x,y);c=np.minimum(rr,1.02)*TH
lat=np.arcsin(np.clip(np.where(rr>1e-6,y/np.maximum(rr,1e-6)*np.sin(c),0),-1,1)).astype(np.float32);lon=np.arctan2(x/np.maximum(rr,1e-6)*np.sin(c),np.cos(c)).astype(np.float32)
P=np.stack([np.cos(lat)*np.sin(lon),np.sin(lat),np.cos(lat)*np.cos(lon)],-1).astype(np.float32)
D2=np.pi/180
def vec(la,lo):la*=D2;lo*=D2;return np.array([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)],np.float32)
def pos(la,lo):   # to pixels
    v=vec(la,lo);cc=np.arccos(np.clip(v[2],-1,1));k=cc/TH/max(np.hypot(v[0],v[1]),1e-6);return (v[0]*k+1)/2*(N-1),(1-v[1]*k)/2*(N-1)
def nz(k,seed):
    a=np.random.default_rng(seed).standard_normal((k+4,k+4)).astype(np.float32);o=zoom(a,(N+8)/k,order=3)[:N,:N];return o/o.std()
f1,f2,f3,f4,f5=nz(9,1),nz(26,2),nz(70,3),nz(190,4),nz(520,5)
wob=f2*.45+f3*.35+f4*.22
def dist(la,lo):return np.arccos(np.clip(P@vec(la,lo),-1,1))/D2       # degrees
# ---- the seas
SEAS=[(33,-16,19.5,1),(28,17.5,11.4,1),(8.5,30,13,1),(15,22,7,.9),(3,37,8,.9),(17,59,7.6,1),(-4,51,9.5,1),(-12,51,7,.9),(5,54,5,.8),(-15.2,35,5.6,1),(-20,-15,9,1),(-26,-9,6,.8),(-14,-22,7,.9),(-24,-39,6.8,1),(-10,-23,6.5,1),(7,-31,10,1),(2,-20,7,.8),
 (18,-52,14.5,1),(32,-57,12,1),(6,-52,12,1),(-4,-47,10,.9),(44,-56,9,.9),(-11,-52,8,.8),(-16,-45,6,.7),(13,4,4.6,.9),(2,1,4.6,.8),(11,-9,5,.9),(57,-30,5.6,.8),(58,-19,5.4,.85),(58,-8,5.2,.85),(57.5,2,5.2,.85),(56.5,12,5.2,.8),(55,22,5,.75),(54,31,4.4,.7),(57,-40,5.4,.8),(53,-49,6,.85),(44.5,-31.5,4.6,1),(-1,86,5,.5),(13,85,4.5,.6),(56,80,3.4,.6),(38,30,4.2,.7),(-30,-31,3.4,.6),(-8,-68,2.6,.6),(-37,85,5,.35),(-45,92,5,.35),(24,42,4,.4),(-2,-62,4,.5)]
# the shores are where lava stopped, not where a compass drew: shift the ground before measuring
g1,g2,g3,g4=nz(7,31),nz(7,32),nz(22,33),nz(22,34);g5,g6=nz(64,35),nz(64,36)
dla=(g1*1.9+g3*1.25+g5*.55)*D2;dlo=(g2*1.9+g4*1.25+g6*.55)*D2
la2=lat+dla;lo2=lon+dlo/np.maximum(np.cos(lat),.25);P2=np.stack([np.cos(la2)*np.sin(lo2),np.sin(la2),np.cos(la2)*np.cos(lo2)],-1).astype(np.float32)
fld=np.zeros((N,N),np.float32)
for la,lo,r,k in SEAS:
    d=np.arccos(np.clip(P2@vec(la,lo),-1,1))/D2/r;fld+=k*np.clip(1.45-d,0,1.45)**2*.95/.2025*.30
lvl=fld-.285-.055*f3-.035*f4-.05*f2;sea=np.clip(lvl,-1,1);m=np.clip((lvl+.012)/.05,0,1);mare=m*m*(3-2*m)
H=np.zeros((N,N),np.float32)        # km
H+=(f1*.40+f2*.34+f3*.28)*(1-mare)*.9+f4*.13*(1-mare*.93)+f5*.055*(1-mare*.9)+(1-mare)*1.1
H+=mare*(f2*.05+f3*.03)
# wrinkle ridges, and the basin walls that still stand
rid=np.exp(-(np.abs(f2*.6+f3*.25)/.10)**2)*mare*np.clip((sea-.10)/.2,0,1);H+=rid*.13
def arc(la,lo,r,wd,h,a0,a1):
    d=dist(la,lo);v=vec(la,lo);e=np.cross([0,1,0],v);e/=np.linalg.norm(e);n=np.cross(v,e);a=np.degrees(np.arctan2(P@e,P@n))%360
    k=np.minimum(np.clip(((a-a0)%360)/14,0,1),np.clip(((a1-a)%360)/14,0,1))*(((a-a0)%360)<((a1-a0)%360))
    return np.exp(-((d-r+wob*.5)/wd)**2)*h*k*(.55+.45*np.clip(1+f3*.6+f4*.6,0,2.5))
H+=arc(33,-16,19.6,1.5,3.6,95,205)+arc(33,-16,19.4,1.2,2.2,330,95)+arc(28,17.5,11.6,1.1,1.5,0,359)*.7+arc(17,59,8.8,1.2,2.4,0,359)*.8+arc(-15,35,14,1.2,2.2,180,300)+arc(-24,-39,7.6,1.0,1.4,0,359)*.7
# ---- craters. d in km; 1 degree = 30.3 km
alb=np.zeros((N,N),np.float32);ray=np.zeros((N,N),np.float32)
def crater(la,lo,d,age=.5,dark=0,peak=None,rays=0,depth=None):
    r=d/2/30.3;px,py=pos(la,lo)
    if not(0<=px<N and 0<=py<N):return
    big=int(r*D2/TH*N/2*(2.6 if d<300 else 1.8)*1.35)+4;x0,x1,y0,y1=max(0,int(px)-big),min(N,int(px)+big),max(0,int(py)-big),min(N,int(py)+big)
    if x1<=x0 or y1<=y0:return
    s=np.s_[y0:y1,x0:x1];dd=np.arccos(np.clip(P[s]@vec(la,lo),-1,1))/D2/r
    dd=dd*(1+(.035*f3[s]+.03*f4[s])*(1 if d>25 else .5))
    dp=depth if depth else (d*.196 if d<16 else 1.05*d**.30*.92);dp*=(1-.72*age);rim=dp*.30
    fl=np.clip((d-16)/60,0,.62)            # how much of it is flat
    t=np.clip((dd-fl)/(1-fl),0,1);bowl=-(dp-rim)*(1-t**(2.1 if fl>.05 else 2))+rim*t**6
    if d>30:bowl+=(np.sin(t*18+f3[s])*.045*dp*np.sin(np.pi*t))*(1-age)       # terraces
    out=rim*np.maximum(dd,1)**-3.2
    prof=np.where(dd<1,bowl,out*np.clip((2.6-dd)/1.2,0,1))
    k=np.clip((2.4-dd)/1.0,0,1)*np.clip(1.15-age,0,1) if d>40 else 0
    base=H[s];lvl=float(np.mean(base[dd<1.15])) if (dd<1.15).any() else 0
    H[s]=np.where(dd<1.0,base*(age*.55+.12)+lvl*(1-age*.55-.12),base)+prof
    if d>40:H[s]+=np.where(dd>1,(f4[s]*.10+f5[s]*.07)*dp*.35*k,0)
    if peak if peak is not None else (d>38 and age<.6):
        q=dd/.13*(1+.25*f4[s]);H[s]+=dp*.42*np.exp(-q*q)*(.8+.3*f5[s])
    if dark:mare[s]=np.maximum(mare[s],np.clip((.80-dd)/.08,0,1)*dark)
    if age<.25:alb[s]+=np.clip(1.25-dd,0,1)*.16*(1-age*4)*(1 if d<60 else .8)
    if rays:
        n=int(9+rays*9);g=np.random.default_rng(int(d*7+la*13)+9999);dg=np.arccos(np.clip(P@vec(la,lo),-1,1))/D2/r;v=vec(la,lo);e=np.cross([0,1,0],v);e/=np.linalg.norm(e);nn=np.cross(v,e);a=np.arctan2(P@e,P@nn)
        acc=np.zeros((N,N),np.float32)
        for _ in range(n):
            a0=g.uniform(-np.pi,np.pi);L=g.uniform(5,14)*(1+1.6*(rays>1)*g.random()**2);wd=g.uniform(.10,.30);off=g.uniform(-.8,.8);da=(a-a0+np.pi)%(2*np.pi)-np.pi
            perp=np.sin(da)*dg-off;al=np.cos(da)*dg;acc+=np.exp(-(perp/(wd*(1+al*.05)))**2)*(al>0)*np.clip(1-al/L,0,1)*np.clip((al-1)/.5,0,1)*(.35+.65*np.clip(.5+f4*.5+f3*.3,0,1.4))
        halo=np.clip((3.4-dg)/2.4,0,1)*(dg>1)*.75
        ray[:]+=(np.clip(acc,0,1.3)+halo*(.7+.3*np.clip(f4,-1,1)))*min(1,rays)*.95
# the crowd: counts that fall off as size goes up, thinner on the seas because they are younger
def crowd(n,dmin,dmax,seed,b=2.0):
    g=np.random.default_rng(seed);u=g.random(n);d=(dmin**-b+u*(dmax**-b-dmin**-b))**(-1/b);z=g.uniform(np.cos(TH),1,n);ph=g.uniform(0,6.283,n);q=np.sqrt(1-z*z)
    for i in np.argsort(-d):
        v=(q[i]*np.cos(ph[i]),q[i]*np.sin(ph[i]),z[i]);la=np.degrees(np.arcsin(v[1]));lo=np.degrees(np.arctan2(v[0],v[2]));px,py=pos(la,lo);ix,iy=int(px),int(py)
        if not(0<=ix<N and 0<=iy<N):continue
        if mare[iy,ix]>.5 and g.random()<.955:continue
        crater(la,lo,d[i],min(.92,g.beta(2.2,1.5)*.95) if mare[iy,ix]<.5 else g.uniform(.1,.6))
crowd(150,60,190,3,1.6);crowd(1500,18,62,4)
GREAT=[(-58.4,-14.4,225,.62),(-50,-6.3,180,.8),(-49.5,-21.7,157,.6),(-33,-5,227,.88),(-9.3,-1.9,154,.68),(-13.7,-3.2,111,.5),(-18.2,-1.9,97,.35),(-11.4,26.4,110,.2),(-13.2,24,98,.6),(-18.1,23.4,104,.75),(31.8,29.9,95,.6),(50,17,87,.3),(44,16,67,.25),
 (33.9,1.2,55,.18),(30.7,1.5,39,.2),(14.5,-11.3,58,.35),(-17.6,-40.1,110,.62),(-25.3,60.4,177,.42),(-5.5,5,138,.85),(-11.2,4,114,.65),(-33,1,128,.6),(-41,6,126,.7),(-45,40,199,.9),(27.7,56,126,.6),(46.7,44,87,.45),(46.7,39,69,.45),(-30,32,88,.3),
 (-21.5,33,112,.8),(-20.7,-22,61,.15),(2,-67.6,114,.7),(62,-42,150,.8),(-25.5,-1.9,115,.75),(-28.4,-1,108,.75),(-70.6,-5.8,111,.15),(-16.4,61.6,131,.75),(20.8,46,63,.3),(-57.4,-66,200,.6),(-51.9,-39,90,.5),(-63,-26,120,.6),(-55,-20,60,.5),(-65,2,110,.7),(-62,20,130,.7),(-55,30,100,.75),(-38,-28,95,.7),(66,-2,110,.7),(65,15,95,.7),(72,-20,100,.6),(-7,-14,48,.3),(3.3,-22.9,43,.2),(-.3,-26.5,38,.2),(24,-1.5,30,.3)]
for la,lo,d,a in GREAT:crater(la,lo,d,a)
for la,lo,d,k in((51.6,-9.4,101,1),(29.7,-4,83,1),(-5.5,-68.3,173,1),(53.9,57,123,.85),(-44.5,-55,206,.55),(25.0,-2.0,20,0)):crater(la,lo,d,.55,dark=k,peak=False)
crowd(9000,6,19,5);crowd(26000,3.0,6.2,6)
for q in((-43.3,-11.2,85,.0,2.0),(9.7,-20.1,93,.03,1.0),(8.1,-38,31,.0,.95),(23.7,-47.4,40,.0,.9),(16.1,46.8,28,.0,.7),(-8.9,61,132,.12,.55),(-32.5,54,75,.08,.6),(73,-10,51,.05,.7),(-24.7,-63.9,18,0,.8),(-4.3,20,9,0,.5),(22,-29.5,16,0,.35),(-16,40,17,0,.4),(4.5,50,12,0,.5),(35,55,16,0,.35)):crater(q[0],q[1],q[2],q[3],rays=q[4])
crowd(1200,2.5,8,9)
np.save('moonH.npy',H.astype(np.float32))
# ---- what colour it is: two greys, and the bright dust thrown over both
A=.150+.006*f1+.006*f2+.0045*f3+.006*f4+.007*f5;A-=.030*np.clip((lvl+.32)/.32,0,1)*(1-mare);tone=.5+.5*np.tanh(f1*.7+f2*.25);S_=.066+.020*tone+.0035*f4+.0025*f5+.012*np.clip(.25-lvl,0,.25)/.25
A=A*(1-mare)+S_*mare;A+=np.clip(alb,0,.25)*.55*(1-.35*mare);A+=np.clip(ray,0,1.2)*(.105-.012*mare)
sl=np.hypot(*np.gradient(G(H,1.0)));A*=1+np.clip(sl*.35-.02,0,.35)
warm=np.clip(.5+.35*f1+.2*f2,0,1)*mare            # some seas are bluer (titanium), some redder. barely.
# ---- light, in C: march toward the Sun across the ground from every point, with the Sun half a degree wide made a little wider
src=r'''
#include <math.h>
static float smp(const float*H,int N,float x,float y){if(x<0)x=0;if(y<0)y=0;if(x>N-1.001f)x=N-1.001f;if(y>N-1.001f)y=N-1.001f;int i=(int)x,j=(int)y;float u=x-i,v=y-j;const float*p=H+(long)j*N+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[N]*(1-u)+p[N+1]*u)*v;}
void sh(const float*H,const float*P,const float*L,int N,float TH,float ex,float*out,float*amb){
  const float RM=1737.4f;
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){long k=(long)j*N+i;const float*n=P+3*k;float h0=smp(H,N,i,j)*ex+0.02f;float r0=RM+h0;float mu=n[0]*L[0]+n[1]*L[1]+n[2]*L[2];float s=1.0f;
    if(mu>-0.03f){float px=n[0]*r0,py=n[1]*r0,pz=n[2]*r0;float t=1.2f;float mn=9;for(int q=0;q<130;q++){float X=px+L[0]*t,Y=py+L[1]*t,Z=pz+L[2]*t;float r=sqrtf(X*X+Y*Y+Z*Z);float alt=r-RM;if(alt>11.0f*ex&&mu>0)break;if(Z<=0)break;float cc=acosf(Z/r);float rh=sqrtf(X*X+Y*Y);float kk=cc/TH/(rh>1e-4f?rh:1e-4f);float gx=(X*kk+1)*0.5f*(N-1),gy=(1-Y*kk)*0.5f*(N-1);if(gx<0||gy<0||gx>N-1||gy>N-1)break;
        float d=(alt-smp(H,N,gx,gy)*ex)/t;if(d<mn)mn=d;if(mn<-0.02f)break;t*=1.055f;t+=0.15f;if(t>900)break;}
      s=(mn+0.006f)/0.018f;s=s<0?0:s>1?1:s;s=s*s*(3-2*s);}else s=0;
    out[k]=s;
    float a=0;for(int q=0;q<8;q++){float an=q*0.7853982f+0.3f*((i*7+j*13)%5);float mx=0;for(int w=2;w<26;w+=3){float d=(smp(H,N,i+cosf(an)*w,j+sinf(an)*w)-smp(H,N,i,j))*ex/(w*(2*TH*RM/N));if(d>mx)mx=d;}a+=1.0f-mx/sqrtf(1+mx*mx);}amb[k]=a/8;}
}'''
open('/tmp/sh.c','w').write(src);subprocess.check_call('gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC /tmp/sh.c -o /tmp/sh.so -lm',shell=True);C=ctypes.CDLL('/tmp/sh.so')
EX=1.35      # heights a third taller than life, so they carry at this size
sun=np.array([.70,.25,.62],np.float32);sun/=np.linalg.norm(sun);S=np.empty((N,N),np.float32);Am=np.empty((N,N),np.float32);p=lambda a:np.ascontiguousarray(a,np.float32).ctypes.data_as(ctypes.c_void_p)
Hc=np.ascontiguousarray(H,np.float32);Pc=np.ascontiguousarray(P);C.sh(p(Hc),p(Pc),p(sun),N,ctypes.c_float(TH),ctypes.c_float(EX),S.ctypes.data_as(ctypes.c_void_p),Am.ctypes.data_as(ctypes.c_void_p))
# the ground's own slope
km=2*TH*1737.4/N;gy,gx=np.gradient(Hc*EX);gx/=km;gy/=-km
er=np.stack([x/np.maximum(rr,1e-6)*np.cos(c),y/np.maximum(rr,1e-6)*np.cos(c),-np.sin(c)],-1);et=np.stack([-y/np.maximum(rr,1e-6),x/np.maximum(rr,1e-6),0*x],-1)
gr=(gx*x+gy*y)/np.maximum(rr,1e-6);gt=(-gx*y+gy*x)/np.maximum(rr,1e-6)*(c/np.maximum(np.sin(c),1e-3))
Nn=P-er*gr[...,None]-et*gt[...,None];Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)
mu0=np.clip(Nn@sun,0,1);muS=np.clip(P@sun,-.05,1)
lit=2*mu0/(mu0+.55)*.62+mu0*.42       # the Moon does not shade like a ball of chalk: it stays bright almost to its edge
L=A*lit*S;E=A*(.35+.65*Am)
np.savez_compressed('moon_l.npz',L=L.astype(np.float16),E=E.astype(np.float16),A=A.astype(np.float16),warm=warm.astype(np.float16))
q=lambda a,k:np.clip(np.sqrt(np.clip(a/k,0,1))*255+.5,0,255).astype(np.uint8)
im=np.stack([q(L,.34),q(E,.34),(np.clip(.5+(warm-.5)*mare*.8,0,1)*255).astype(np.uint8)],-1)
I=Image.fromarray(im);I.save('site/machines/moon.webp',quality=90,method=6);I.resize((N//2,N//2),Image.LANCZOS).save('site/machines/moon-1k.webp',quality=88,method=6)
v=np.clip((L/.30)[...,None]*np.array([1,.985,.955])+E[...,None]*np.array([.02,.03,.055])*3,0,1)**.85;Image.fromarray((v*255).astype(np.uint8)).resize((1400,1400),Image.LANCZOS).save('moon.jpg',quality=90)
print({k:os.path.getsize('site/machines/'+k)//1024 for k in('moon.webp','moon-1k.webp')})
