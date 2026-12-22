import numpy as np,json,struct,sys,os
from PIL import Image,ImageFilter
OUT='/home/claude/vec/site/machines';os.makedirs(OUT,exist_ok=True)
def srgb(a):a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def im(a):return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
def go(key,src):
    pre='b_' if src=='vector' else f'b_{src}_'
    L=lambda n:np.load(f'{pre}{n}.npy').astype(np.float32)
    c=im(srgb(L('color')));o=im(L('orm'));n=im(L('normal'));r,g,b=o.split();o=Image.merge('RGB',(r.filter(ImageFilter.GaussianBlur(1.2)),g,b))
    f=L('fire').mean(2);h=np.asarray(im(L('heat')).resize((1024,1024),Image.BOX)).astype(np.float32)[...,1]/255
    lit=f[(f>0.002)&(h<.5)];q=1.6 if src=='vector' else max(.02,float(np.percentile(lit,99)))
    gl=im(np.stack([np.sqrt(np.clip(f/q,0,1)),h,0*h],2));r,g,b=gl.split();gl=Image.merge('RGB',(r.filter(ImageFilter.GaussianBlur(1.6)),g,b))
    tot=0
    for x,nm,ql in((c,'color',86),(o,'orm',82),(n,'normal',90),(gl,'glow',86)):
        x.save(f'{OUT}/{key}-{nm}.webp',quality=ql,method=6);tot+=os.path.getsize(f'{OUT}/{key}-{nm}.webp')
        x.resize((1024 if nm!='glow' else 512,)*2,Image.LANCZOS if nm!='normal' else Image.BOX).save(f'{OUT}/{key}-{nm}-1k.webp',quality=ql,method=6)
    G=np.load('geo.npz' if src=='vector' else f'geo_{src}.npz');co,no,uv,tri=G['co'],G['no'],G['uv'],G['tri']
    part=G['part'] if 'part' in G else np.zeros(len(tri)//3,int);names=[str(x) for x in G['names']] if 'names' in G else ['body']
    S=5.4/32767
    k=np.concatenate([np.round(co/S),np.round(no*127)*1000003,np.round(uv*65535)*7],1).astype(np.int64)
    _,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);T=inv.reshape(-1)[tri].reshape(-1,3)
    ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[ok];part=part[ok];od=np.argsort(part,kind='stable');T=T[od];part=part[od];idx=T.reshape(-1)
    u,fi=np.unique(idx,return_index=True);order=u[np.argsort(fi)];rm=np.full(len(first),-1);rm[order]=np.arange(len(order));idx=rm[idx];v=first[order]
    nv=len(v)
    if nv%2:v=np.append(v,v[-1]);nv+=1
    i32=nv>65535;parts=[]
    for i,nm in enumerate(names):
        w=np.nonzero(part==i)[0]
        if len(w):parts.append(dict(name=nm,a=int(w[0]*3),n=int(len(w)*3)))
    hd=json.dumps(dict(nv=nv,ni=len(idx),i32=bool(i32),s=S,parts=parts)).encode();hd+=b' '*((4-(4+len(hd))%4)%4)
    raw=struct.pack('<I',len(hd))+hd+np.round(co[v]/S).astype('<i2').tobytes()+np.round(np.clip(uv[v],0,1)*65535).astype('<u2').tobytes()+idx.astype('<u4' if i32 else '<u2').tobytes()+np.round(np.clip(no[v],-1,1)*127).astype('i1').tobytes()
    open(f'{OUT}/{key}.bin','wb').write(raw);print(key,'verts',nv,'tris',len(idx)//3,'q',round(q,3),'KB',(tot+len(raw))//1024,parts)
for a in sys.argv[1:]:go(*a.split('='))
