# clouds of condensing iron, lit from six sides so the game can light them from anywhere. volumes, not shells.
import numpy as np,sys
from scipy.ndimage import gaussian_filter as G,zoom
from PIL import Image
NX,NY,NZ=512,496,136;HX,HY,HZ=1.5,1.45,1.15;YC=-.30   # the frame hangs low: there is rain under it
O='site/machines/'
def noise(R,n,base):   # tileable-ish value noise at a frequency, cheap
    s=[max(3,int(round(q*base))+3) for q in (HZ*2,HY*2,HX*2)];a=R.standard_normal(s).astype(np.float32)
    o=zoom(a,(NZ/(s[0]-2),NY/(s[1]-2),NX/(s[2]-2)),order=2)[:NZ,:NY,:NX];return o/o.std()
def cloud(seed,puffs,flat):
    R=np.random.default_rng(seed)
    Z,Y,X=np.meshgrid(np.linspace(-HZ,HZ,NZ,dtype=np.float32),np.linspace(YC+HY,YC-HY,NY,dtype=np.float32),np.linspace(-HX,HX,NX,dtype=np.float32),indexing='ij')
    S=[]
    for i in range(puffs):
        a=R.uniform(0,6.28);q=R.uniform(.1,1)**.6;c=np.array([np.cos(a)*q*.72,R.uniform(-.22,.12)+.22*(1-q),np.sin(a)*q*.5]);r=R.uniform(.26,.42)*(1.15-.45*q);S.append((c,r,0))
    for lv,(n,lo,hi) in enumerate(((9,.36,.58),(7,.30,.5))):
        for c,r,l in [s for s in S if s[2]==lv]:
            for _ in range(n):
                d=R.standard_normal(3)+np.array([0,.55,0]);d/=np.linalg.norm(d);S.append((c+d*r*R.uniform(.75,1.0),r*R.uniform(lo,hi),lv+1))
    P=np.array([np.r_[c,r] for c,r,_ in S]);lo=(P[:,:2]-P[:,3:]).min(0);hi=(P[:,:2]+P[:,3:]).max(0);k=np.array([2.36,1.72])/(hi-lo);mid=(lo+hi)/2     # every cloud fills the space it takes up: what you see is what you hit
    km=k.min();S=[(np.array([(c[0]-mid[0])*k[0],(c[1]-mid[1])*k[1],c[2]*km]),r*(k[0]*k[1])**.5,l) for c,r,l in S]
    D=np.full(X.shape,-1,np.float32)
    for c,r,_ in S:
        m=r+.12;sl=tuple(slice(max(0,int((v-m+h)/(2*h)*n)),min(n,int((v+m+h)/(2*h)*n)+2)) for v,h,n in((c[2],HZ,NZ),(YC-c[1],HY,NY),(c[0],HX,NX)))
        d=r-np.sqrt((X[sl]-c[0])**2+(Y[sl]-c[1])**2+(Z[sl]-c[2])**2);D[sl]=np.maximum(D[sl],d)
    n1=noise(R,0,2.2);n2=noise(R,0,5.5);n3=noise(R,0,13);n4=noise(R,0,30)
    f=np.abs(n2)*.6+np.abs(n3)*.35+np.abs(n4)*.2
    D+=.04*n1-.085*(f-.55)
    base=np.clip((Y+.80+.05*n1)/.16,0,1) if flat else 1   # it condenses at a level: the underside is flatter than the top
    edge=np.clip(D/.10,0,1);edge=edge*edge*(3-2*edge)
    rag=np.clip((D+.10)/.14,0,1)*np.clip(n2*.5+n3*.35-.35,0,1)*.10       # torn wisps past the edge
    lim=np.clip((1.0-np.sqrt((X/1.42)**2+(Y/1.1)**2))/.10,0,1)
    return ((edge*(.65+.35*np.clip(.6+.3*n1+.25*n3,0,1.4))+rag)*base*lim).astype(np.float32),R
def light(d,ax,flip):      # how much light gets this far in, from one side: straight through, and by many small bounces
    h={0:2*HZ/NZ,1:2*HY/NY,2:2*HX/NX}[ax]
    t=np.flip(np.cumsum(np.flip(d,ax),ax),ax) if flip else np.cumsum(d,ax)
    t=(t-d*.5)*h*SIG;ts=G(t,(2.2,4,4.5))
    return .62*np.exp(-t)+.25*np.exp(-.32*ts)+.13*np.exp(-.10*ts)
SIG=21.
def make(i,seed,puffs,flat):
    d,R=cloud(seed,puffs,flat);hz=2*HZ/NZ
    a=1-np.exp(-d*SIG*1.5*hz);T=np.cumprod(np.concatenate([np.ones((1,NY,NX),np.float32),1-a[:-1]]),0)   # z index 0 is nearest the eye
    w=T*a;al=w.sum(0)
    six=[]
    for ax,fl in((2,True),(2,False),(1,False),(1,True),(0,False),(0,True)):   # right left top bottom front back
        six.append((w*light(d,ax,fl)).sum(0)/np.maximum(al,1e-3))
    # light from behind also comes straight through the thin of it, thrown forward by the drops: the bright lining
    od=-np.log(np.maximum(1-al,1e-4));six[5]=six[5]+.9*np.exp(-od*.9)*np.clip(od*1.6,0,1)
    # the rain: iron, still molten, let go from the underside
    rain=np.zeros((NY,NX),np.float32);bot=(d.sum(0)>3)
    for _ in range(170):
        x=int(np.clip(R.normal(.5,.19),.1,.9)*NX);c=np.where(bot[:,x])[0]
        if not len(c):continue
        y0=c[-1]-int(R.uniform(2,34));L=int(R.uniform(5,26));v=R.uniform(.25,1)**2;off=int(abs(R.normal(0,55)))
        for k in range(L):
            y=y0+off+k
            if 0<=y<NY-8:rain[y,x]+=v*(k/L)**1.5*np.exp(-off/80)
    rain=np.clip(G(rain,(.8,.75))*2.6,0,1)
    core=np.clip((six[2]*0+1-np.minimum(1,(six[0]+six[1]+six[2]+six[4])*.95)),0,1)*np.clip(al*1.1-.2,0,1)   # deep folds, where it is still hot
    print(i,'cover',(al>.5).mean(),'half w',np.where((al>.5).any(0))[0][[0,-1]]/NX*2*HX-HX,'half h',np.where((al>.5).any(1))[0][[0,-1]]/NY*2*HY-HY-YC,flush=True)
    return [np.clip(q,0,1.25)/1.25 for q in six]+[al,rain,core]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as p:C=p.starmap(make,[(0,11,9,1),(1,29,7,1),(2,47,12,1),(3,63,8,1)],chunksize=1)
    def atlas(chs):
        o=np.zeros((NY*2,NX*2,3),np.uint8)
        for i,c in enumerate(C):
            y,x=(i//2)*NY,(i%2)*NX
            for k,ch in enumerate(chs):o[y:y+NY,x:x+NX,k]=(np.sqrt(np.clip(c[ch],0,1)) if ch<6 else np.clip(c[ch],0,1))*255+.5
        return Image.fromarray(o)
    for n,chs in(('a',(0,1,2)),('b',(3,4,5)),('m',(6,7,8))):
        im=atlas(chs);im.save(O+f'iron-{n}.webp',quality=90,method=6);im.resize((im.width//2,im.height//2),Image.BOX).save(O+f'iron-{n}-1k.webp',quality=88,method=6)
    # look: night (red from below, star behind), terminator, day
    P=[]
    for L in(dict(s=(.35,.1,-.93),i=.35,g=(.30,.07,.03),bg=(.012,.013,.02)),dict(s=(.6,.25,-.75),i=1.3,g=(.42,.12,.05),bg=(.02,.02,.03)),dict(s=(.3,.8,-.5),i=2.2,g=(.75,.30,.16),bg=(.35,.16,.10))):
        row=[]
        for c in C:
            s=np.array(L['s']);s=s/np.linalg.norm(s);R_,L_,T_,B_,F_,K_=c[:6];li=(R_ if s[0]>0 else L_)*s[0]**2+(T_ if s[1]>0 else B_)*s[1]**2+(F_ if s[2]>0 else K_)*s[2]**2
            col=li[...,None]*1.25*L['i']*np.array([.92,.96,1])*.62+(B_*1.25)[...,None]*np.array(L['g'])*.8+(F_*.02+T_*.03)[...,None]*np.array([.6,.7,1])+c[8][...,None]*np.array([.20,.035,.008])*.6
            a=c[6][...,None];o=col*a+np.array(L['bg'])*(1-a)+c[7][...,None]*np.array([1,.42,.13])*.9;row.append(1-np.exp(-o*1.15))
        P.append(np.concatenate(row,1))
    Image.fromarray((np.clip(np.concatenate(P),0,1)*255).astype(np.uint8)).save('pr_cloud.jpg',quality=90)
    import os;print({x:os.path.getsize(O+x)//1024 for x in os.listdir(O) if x.startswith('iron')})
