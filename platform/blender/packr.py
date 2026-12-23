
import numpy as np,json,struct,os
from PIL import Image,ImageFilter
O='site/machines/'
def srgb(a):a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def im(a):return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
import sys
for f in(sys.argv[1:] or('rock','ice')):
    L=lambda n:np.load(f'r_{f}_{n}.npy').astype(np.float32)
    o=im(L('orm'));r,g,b=o.split();o=Image.merge('RGB',(r.filter(ImageFilter.GaussianBlur(1)),g,b))
    for x,n,q in((im(srgb(L('color'))),'color',86),(o,'orm',80),(im(L('normal')),'normal',90)):
        x.save(O+f'{f}-{n}.webp',quality=q,method=6);x.resize((x.width//2,x.height//2),Image.BOX).save(O+f'{f}-{n}-1k.webp',quality=q,method=6)
    G=np.load(f'r_{f}.npz');S=1.8/32767;hd=[];body=b''
    for i in range(int(G['n'])):
        co,no,uv,tri=(G[k+str(i)] for k in('co','no','uv','tri'));k=np.concatenate([np.round(co/S),np.round(no*127)*1000003,np.round(uv*65535)*7],1).astype(np.int64)
        _,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);ix=inv.reshape(-1)[tri];v=first
        if len(v)%2:v=np.append(v,v[-1])
        ix=ix[:len(ix)//3*3];assert len(v)<65536
        raw=np.round(co[v]/S).astype('<i2').tobytes()+np.round(np.clip(uv[v],0,1)*65535).astype('<u2').tobytes()+ix.astype('<u2').tobytes()+np.round(np.clip(no[v],-1,1)*127).astype('i1').tobytes();raw+=b'\0'*(-len(raw)%4)
        hd.append(dict(nv=len(v),ni=len(ix),len=len(raw)));body+=raw
    h=json.dumps(dict(s=S,g=hd)).encode();h+=b' '*(-(4+len(h))%4);open(O+f+'.bin','wb').write(struct.pack('<I',len(h))+h+body)
    print(f,[(q['nv'],q['ni']//3) for q in hd],sum(os.path.getsize(O+x) for x in os.listdir(O) if (x.startswith(f+'-') or x==f+'.bin') and '1k' not in x)//1024,'KB')
