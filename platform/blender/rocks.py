import bpy,math,random,sys,time,numpy as np
from mathutils import Vector,Matrix,noise
FAM=sys.argv[1];random.seed({'rock':11,'ice':5,'iron':23,'lava':31,'mars':47,'slag':61,'knot':73}[FAM]);R=random
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;vl=bpy.context.view_layer
def link(me,n):
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);return o
def ico(sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);return bpy.context.active_object
def rv():
    z=R.uniform(-1,1);a=R.uniform(0,6.283);s=math.sqrt(1-z*z);return Vector((s*math.cos(a),s*math.sin(a),z))
def chunk(c,r,angular=.5,sub=3,sq=None):
    """one boulder: a lump with a few broken faces"""
    o=ico(sub);off=rv()*50;cuts=[(rv(),R.uniform(.55,.92)) for _ in range(int(3+angular*9))];S=sq or Vector((R.uniform(.7,1.15),R.uniform(.7,1.15),R.uniform(.65,1.1)));M=rv().to_track_quat('Z','Y').to_matrix()
    for v in o.data.vertices:
        p=v.co.copy();p*=1+.28*noise.noise(p*1.3+off)+.10*noise.noise(p*3.7+off)
        for n,d in cuts:
            k=p.dot(n)-d
            if k>0:p-=n*k*(.6+.4*angular)
        v.co=M@Vector((p.x*S.x,p.y*S.y,p.z*S.z))*r+c
    return o
def fuse(L,vox,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    vl.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=vl.objects.active;o.name=name;m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox;bpy.ops.object.modifier_apply(modifier='r');return o
def craters(o,n,rmin,rmax,depth=.32):
    V=o.data.vertices;co=np.empty(len(V)*3,np.float32);V.foreach_get('co',co);co=co.reshape(-1,3).astype(np.float64)
    for i in range(n):
        r=rmin*(rmax/rmin)**(R.random()**2.2);c=co[R.randrange(len(co))];nrm=c/np.linalg.norm(c);d=np.linalg.norm(co-c,axis=1)/r;w=d<2.0
        k=np.where(d<1,(d*d-1)*depth,0)+np.exp(-((d-1)/.22)**2)*depth*.36;co[w]+=nrm*(k[w]*r)[:,None]
    V.foreach_set('co',co.reshape(-1).astype(np.float32));o.data.update()
def rough(o,amp,fr,ridged=0):
    off=rv()*30;N=[v.normal.copy() for v in o.data.vertices]
    for v,n in zip(o.data.vertices,N):
        q=v.co*fr+off;h=noise.fractal(q,.9,2.1,5)
        if ridged:h=h*(1-ridged)+ridged*(.5-abs(noise.noise(q*.7)))*1.3
        v.co+=n*h*amp
def skinned(base,count,rmin,rmax,sink,ang,pw=2.6):   # boulders sitting in a surface
    bvh=[v.co.copy() for v in base.data.vertices];L=[base]
    for i in range(count):
        r=rmin*(rmax/rmin)**(R.random()**pw);c=R.choice(bvh);L.append(chunk(c-c.normalized()*r*sink,r,ang,2 if r<.11 else 3))
    return L
def keep(o):   # one body: whatever is not touching it is gone
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);vl.objects.active=o;bpy.ops.mesh.separate(type='LOOSE');P=sorted(bpy.context.selected_objects,key=lambda x:-len(x.data.vertices))
    if P[0]!=o:o.data,P[0].data=P[0].data,o.data;P=[o]+[p for p in P if p!=o]
    for p in P[1:]:bpy.data.objects.remove(p)
H=[]
if FAM=='rock':
    o=chunk(Vector(),1,.25,6,Vector((1.30,.84,.90)));craters(o,130,.05,.46);rough(o,.035,2.6,.4);craters(o,60,.03,.10,.28);H.append(fuse([o],.022,'eros'))
    a=chunk(Vector((-.52,.05,0)),.78,.4,5);b=chunk(Vector((.62,-.04,.05)),.60,.4,5);n=fuse([a,b],.04,'n');H.append(fuse(skinned(n,230,.045,.30,.35,.8),.022,'itokawa'))
    o=ico(6)
    for v in o.data.vertices:
        p=v.co;rr=math.hypot(p.x,p.y);l=abs(p.z);v.co=p*(1.0+.16*math.exp(-(l/.20)**2)-.10*l)*(1+.09*noise.noise(p*1.6+Vector((7,1,3))))
    craters(o,14,.12,.34,.22);H.append(fuse(skinned(o,210,.05,.24,.15,.95),.022,'bennu'))
    o=chunk(Vector(),1.12,1.0,6,Vector((1.18,.80,.92)));rough(o,.05,2.0,.75);rough(o,.012,9,.3);craters(o,18,.04,.13,.25);H.append(fuse([o],.020,'shard'))
    L=[chunk(rv()*R.uniform(.25,.62),R.uniform(.28,.58),.9,4) for _ in range(15)];n=fuse(L,.04,'n2');H.append(fuse(skinned(n,150,.04,.20,.35,.9),.022,'pile'))
elif FAM=='lava':
    # broken off a sheet of old lava: flat beds, square corners, one side always a clean break
    def beds(o,k,d,tilt):
        off=rv()*20;q=tilt.to_track_quat('Z','Y').to_matrix();qi=q.transposed()
        for v in o.data.vertices:
            p=qi@v.co;h=p.z*k+.35*noise.noise(p*1.6+off);f=h-math.floor(h);e=min(f,1-f);s=max(0,1-e/.16);r=Vector((p.x,p.y,0));l=r.length
            if l>.05:p-=r/l*(s*d+.07*noise.noise(Vector((p.x*1.2,p.y*1.2,math.floor(h)*7.3))+off))
            v.co=q@p
    for k in range(5):
        S=[Vector((1.3,1.0,.55)),Vector((1.1,.9,.80)),Vector((1.5,.85,.62)),Vector((1.0,1.1,.95)),Vector((1.25,1.2,.45))][k]
        o=chunk(Vector(),1.05,1.0,6,S);beds(o,[4.2,3.4,5.0,3.0,5.5][k],.075,(rv()*.25+Vector((0,0,1))).normalized());rough(o,.030,3.0,.55)
        L=[o];n=[0,6,3,9,4][k]
        for _ in range(n):d=rv();d.z*=.5;L.append(chunk(d*R.uniform(.55,.8),R.uniform(.16,.34),1.0,4))
        n2=fuse(L,.022,'l%d'%k);keep(n2);rough(n2,.008,12,.2);H.append(n2)
elif FAM=='mars':
    # come off a canyon wall: beds of old basalt, squared by its joints, chipped by the fall, then sandblasted for a very long time
    def beds(o,k,d,q):
        off=rv()*20;qi=q.transposed()
        for v in o.data.vertices:
            p=qi@v.co;h=p.z*k+.5*noise.noise(p*1.1+off);f=h-math.floor(h);e=min(f,1-f);s=max(0,1-e/.13);r=Vector((p.x,p.y,0));l=r.length
            if l>.05:p-=r/l*(s*d*.8+.13*noise.noise(Vector((p.x*.9,p.y*.9,math.floor(h)*7.3))+off))
            v.co=q@p
    for k in range(5):
        S=[Vector((1.15,.95,.80)),Vector((.95,.90,1.05)),Vector((1.35,.90,.72)),Vector((1.0,1.05,.9)),Vector((1.2,1.05,.62))][k];q=(rv()*.35+Vector((0,0,1))).normalized().to_track_quat('Z','Y').to_matrix()
        o=chunk(Vector(),1.05,1.0,6,S)
        for _ in range(5):                                       # joints: near enough square to each other
            a=q@Vector(R.choice([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]));a=(a+rv()*.22).normalized();d=R.uniform(.52,.80)
            for v in o.data.vertices:
                t=v.co.dot(a)-d
                if t>0:v.co-=a*t*.94
        beds(o,[2.6,3.2,2.2,2.9,3.8][k],.10,q);rough(o,.045,2.2,.5);L=[o]
        for _ in range([2,5,3,9,4][k]):d=rv();L.append(chunk(d*R.uniform(.6,.82),R.uniform(.12,.30),1.0,4))
        n2=fuse(L,.022,'m%d'%k);keep(n2);rough(n2,.012,9,.4);craters(n2,26,.03,.09,.22);H.append(n2)
elif FAM=='knot':
    # dust that never was a world: soot and sand that touched, and stuck, and the gas that froze onto them
    for k in range(5):
        S=[Vector((1.15,.92,.95)),Vector((1.45,.85,.80)),Vector((1.0,1.0,1.0)),Vector((1.25,1.05,.75)),Vector((.95,1.15,.9))][k]
        P=[(Vector(),.46)];L=[chunk(Vector(),.50,.15,3,S)]
        for i in range([34,40,46,36,42][k]):
            b,r=P[int(R.random()**.7*len(P))%len(P)];d=rv();r2=R.uniform(.13,.34)*(1-.25*i/46);c=b+Vector((d.x*S.x,d.y*S.y,d.z*S.z)).normalized()*(r+r2)*.78
            if Vector((c.x/S.x,c.y/S.y,c.z/S.z)).length>1.0-r2*.45:c*=.72
            P.append((c,r2));L.append(chunk(c,r2,R.uniform(.05,.5),3))
        n=fuse(L,.026,'s%d'%k);keep(n);rough(n,.045,3.4,.45);rough(n,.030,9,.35);rough(n,.014,24,.3);H.append(n)
elif FAM=='slag':
    # what is left of the star that died here: iron, thrown out, fallen back, frozen where it splashed. thumbed smooth by its own melting, torn where it broke
    for k in range(5):
        S=[Vector((1.20,.88,.92)),Vector((1.45,1.05,.50)),Vector((.98,1.02,1.0)),Vector((1.0,.85,.9)),Vector((1.62,.68,.66))][k]
        o=chunk(Vector(),1.05,[.35,.6,1.0,.2,.5][k],6,S);L=[o]
        if k in(1,3,4):
            for _ in range([0,5,0,13,7][k]):                    # splashes: a drop, and the neck it hung by
                d=rv();b=d*Vector((S.x*.62,S.y*.62,S.z*.62)).length*.62;r=R.uniform(.15,.36);q=rv()
                for j in range(4):L.append(chunk(b+(d*.75+q*.5)*r*j*.62,r*(1-.17*j)*(1.12 if j==3 else 1),.1,3))
        n=fuse(L,.024,'s%d'%k);keep(n)
        craters(n,[70,44,26,40,44][k],.17,.46,.20)              # thumbprints
        off=rv()*30;tw=[.0,.35,0,.5,.8][k]
        for v in n.data.vertices:
            p=v.co;a=p.x*tw;c,ss=math.cos(a),math.sin(a);p2=Vector((p.x,p.y*c-p.z*ss,p.y*ss+p.z*c));v.co=p2
        n.data.update()
        for _ in range([1,2,3,1,2][k]):                          # and where it broke, it broke flat
            a=rv();d=R.uniform(.62,.82)
            for v in n.data.vertices:
                t=v.co.dot(a)-d-.10*noise.noise(v.co*2.6+off)-.035*noise.noise(v.co*9+off)
                if t>0:v.co-=a*t*.95
        n=fuse([n],.022,'s%d'%k);keep(n);rough(n,.020,3.2,.35);rough(n,.007,15,.3);H.append(n)
elif FAM=='iron':
    # condensing iron: a cloud that heaps up like any cloud, only of metal. billows on billows on billows.
    def puff(c,r,sub):
        o=ico(sub);off=rv()*40
        for v in o.data.vertices:
            p=v.co;v.co=p*r*(1+.16*noise.noise(p*1.7+off)+.07*abs(noise.noise(p*4.1+off)))+c
        return o
    for k in range(4):
        L=[];core=[]
        for i in range([7,9,6,11][k]):
            d=rv();d.z*=.55;c=d*R.uniform(.12,.55);r=R.uniform(.34,.58);core.append((c,r));L.append(puff(c,r,4))
        for c,r in core:
            for _ in range(9):
                n=(rv()+Vector((0,0,.35))).normalized();r2=r*R.uniform(.30,.52);c2=c+n*r*R.uniform(.72,.98);L.append(puff(c2,r2,3))
                for _ in range(4):
                    n2=(rv()*.8+n).normalized();r3=r2*R.uniform(.30,.5);L.append(puff(c2+n2*r2*.92,r3,2))
        o=fuse(L,.024,f'iron{k}');keep(o)
        V=o.data.vertices;co=np.array([v.co[:] for v in V]);N=[v.normal.copy() for v in V];off=rv()*20
        for v,n in zip(V,N):
            q=v.co*5.5+off;v.co+=n*(.030*abs(noise.noise(q))+.016*abs(noise.noise(q*2.6))-.018)*1.6
        H.append(o)
else:
    for k in range(4):
        L=[chunk(Vector(),.50,.2,4)]
        for i in range([26,40,20,54][k]):
            r=[.42,.30,.50,.26][k]*R.uniform(.45,1.1);d=rv();d.x*=[1.15,1.0,.9,1.3][k];L.append(chunk(d*R.uniform(.30,.50+r*.55),r,.45 if R.random()<.5 else 1.0,3))
        n=fuse(L,.035,'c');keep(n);n2=skinned(n,[120,150,80,170][k],.03,.13,.3,.5);o=fuse(n2,.020,f'ice{k}')
        keep(o);s=o.modifiers.new('s','SMOOTH');s.iterations=3;s.factor=.5;vl.objects.active=o;bpy.ops.object.modifier_apply(modifier='s');rough(o,.018,7);H.append(o)
# normalise: the same mean radius as the old ones, so what hits you is what it looks like
for o in H:
    co=np.array([v.co[:] for v in o.data.vertices]);c=co.mean(0);co-=c;m=np.linalg.norm(co,axis=1).mean();co*=1.02/m;r0=np.linalg.norm(co,axis=1);co*=((1.02+(r0-1.02)*.66)/r0)[:,None];o.data.vertices.foreach_set('co',co.reshape(-1).astype(np.float32));o.data.update();r=np.linalg.norm(co,axis=1);print(o.name,len(co),'r',r.min().round(2),r.mean().round(2),r.max().round(2))
# ---- material
M=bpy.data.materials.new('m');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
def nd(t,**k):
    x=N.new(t)
    for a,b in k.items():setattr(x,a,b)
    return x
def mth(op,a,b,cl=False):
    x=nd('ShaderNodeMath',operation=op,use_clamp=cl)
    for i,v in((0,a),(1,b)):
        if isinstance(v,(int,float)):x.inputs[i].default_value=v
        else:L.new(v,x.inputs[i])
    return x.outputs[0]
def rmp(v,a,b,c=0,d=1):
    x=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');L.new(v,x.inputs[0])
    for i,q in enumerate((a,b,c,d)):x.inputs[i+1].default_value=q
    return x.outputs[0]
def mix(f,a,b):
    x=nd('ShaderNodeMix',data_type='RGBA')
    if isinstance(f,(int,float)):x.inputs[0].default_value=f
    else:L.new(f,x.inputs[0])
    for i,v in((6,a),(7,b)):
        if isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
        else:L.new(v,x.inputs[i])
    return x.outputs[2]
co=nd('ShaderNodeTexCoord').outputs['Object']
def nz(s,d=5,r=.6):
    x=nd('ShaderNodeTexNoise');L.new(co,x.inputs['Vector']);x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=d;x.inputs['Roughness'].default_value=r;return x.outputs[0]
geo=nd('ShaderNodeNewGeometry');pt=geo.outputs['Pointiness'];ao=nd('ShaderNodeAmbientOcclusion');ao.samples=8;ao.inputs['Distance'].default_value=.7;AO=ao.outputs['AO'];big,med,fin=nz(1.4),nz(5),nz(24)
if FAM=='rock':
    c=mix(rmp(big,.35,.65),(.255,.245,.235),(.36,.345,.325));c=mix(rmp(med,.45,.7,0,.6),c,(.20,.195,.19));c=mix(rmp(fin,.52,.75,0,.55),c,(.46,.445,.42))
    vo=nd('ShaderNodeTexVoronoi');L.new(co,vo.inputs['Vector']);vo.inputs['Scale'].default_value=6;sep=nd('ShaderNodeSeparateColor');L.new(vo.outputs['Color'],sep.inputs[0]);c=mix(rmp(sep.outputs[0],.70,.95,0,.45),c,(.50,.485,.46))
    c=mix(rmp(pt,.51,.57,0,.75),c,(.56,.545,.52));c=mix(rmp(pt,.49,.43,0,.8),c,(.115,.11,.105))
elif FAM=='lava':
    c=mix(rmp(big,.35,.65),(.150,.128,.112),(.205,.178,.156));c=mix(rmp(med,.45,.7,0,.6),c,(.110,.092,.080));c=mix(rmp(pt,.51,.57,0,.7),c,(.33,.285,.245));c=mix(rmp(pt,.49,.43,0,.85),c,(.055,.045,.038))
    vo=nd('ShaderNodeTexVoronoi');L.new(co,vo.inputs['Vector']);vo.inputs['Scale'].default_value=38;c=mix(mth('MULTIPLY',rmp(vo.outputs['Distance'],.26,.14),rmp(med,.42,.62,0,.8)),c,(.050,.042,.036))
elif FAM=='mars':
    c=mix(rmp(big,.35,.65),(.150,.118,.100),(.215,.165,.134));c=mix(rmp(med,.45,.7,0,.6),c,(.100,.082,.072));c=mix(rmp(pt,.51,.57,0,.6),c,(.31,.235,.185));c=mix(rmp(pt,.49,.43,0,.8),c,(.060,.044,.036));c=mix(rmp(fin,.56,.76,0,.4),c,(.26,.20,.16))
elif FAM=='knot':
    c=mix(rmp(big,.35,.65),(.060,.052,.047),(.105,.092,.082));c=mix(rmp(med,.45,.7,0,.6),c,(.040,.036,.034))
    # frozen gas: in the hollows it is thick, and it has crept out over the rest in feathers
    ic=mth('ADD',mth('MULTIPLY',rmp(nz(2.4,5,.65),.42,.62),.75),rmp(pt,.50,.44,0,.9),cl=True);ic=mth('MULTIPLY',ic,rmp(nz(13,5,.7),.30,.52))
    c=mix(ic,c,mix(rmp(nz(30,3),.35,.65),(.50,.56,.63),(.76,.80,.84)))
elif FAM=='slag':
    c=mix(rmp(big,.35,.65),(.082,.078,.080),(.130,.124,.122));c=mix(rmp(med,.45,.7,0,.6),c,(.050,.047,.048))
    # iron that cooled slowly grew crystals: long blades, in three directions. where the crust is gone you can see them
    def blade(ax,sc):
        v=nd('ShaderNodeVectorMath',operation='DOT_PRODUCT');L.new(co,v.inputs[0]);v.inputs[1].default_value=ax
        w=nd('ShaderNodeMath',operation='SINE');L.new(mth('MULTIPLY',mth('ADD',v.outputs['Value'],mth('MULTIPLY',nz(2.2,2),.10)),sc),w.inputs[0]);return rmp(w.outputs[0],.55,.95)
    bl=mth('MAXIMUM',mth('MULTIPLY',blade((.82,.57,0),46),rmp(nz(3.1,2),.42,.55)),mth('MAXIMUM',mth('MULTIPLY',blade((-.40,.70,.59),52),rmp(nz(2.7,2),.44,.57)),mth('MULTIPLY',blade((.30,-.45,.84),40),rmp(nz(3.7,2),.44,.56))))
    bare=mth('ADD',mth('MULTIPLY',rmp(nz(1.9,3),.50,.62),.80),rmp(pt,.515,.565,0,.95),cl=True)
    c=mix(bare,c,mix(bl,(.300,.292,.285),(.46,.45,.44)));c=mix(rmp(pt,.495,.43,0,.85),c,(.026,.024,.025))
elif FAM=='iron':
    c=mix(rmp(big,.35,.65),(.30,.27,.255),(.44,.40,.37));c=mix(rmp(med,.45,.7,0,.5),c,(.22,.19,.18));c=mix(rmp(pt,.50,.56,0,.8),c,(.62,.58,.54));c=mix(rmp(pt,.50,.42,0,.85),c,(.11,.075,.06))
    vo=nd('ShaderNodeTexVoronoi');L.new(co,vo.inputs['Vector']);vo.inputs['Scale'].default_value=17;drop=mth('MULTIPLY',rmp(vo.outputs['Distance'],.17,.07),rmp(med,.50,.60))    # drops of it, already metal
    hotm=mth('ADD',mth('MULTIPLY',rmp(AO,.62,.12),.9),mth('MULTIPLY',drop,.8),cl=True)
else:
    c=mix(rmp(big,.35,.65),(.86,.89,.93),(.78,.82,.88));c=mix(rmp(med,.56,.74,0,.45),c,(.66,.585,.49));c=mix(rmp(fin,.5,.75,0,.4),c,(.95,.96,.97));c=mix(rmp(pt,.51,.57,0,.8),c,(.98,.985,.99));c=mix(rmp(pt,.495,.42,0,.85),c,(.36,.47,.60))
rr=mth('ADD',.75 if FAM in('rock','lava','mars') else (.50 if FAM=='slag' else .42),mth('MULTIPLY',mth('SUBTRACT',med,.5),.5))
bp=nd('ShaderNodeBump');bp.inputs['Distance'].default_value=.02 if FAM in('rock','lava','mars') else .012;L.new(mth('ADD',mth('MULTIPLY',fin,.7),mth('MULTIPLY',nz(60,3),.4)),bp.inputs['Height'])
bs=nd('ShaderNodeBsdfPrincipled');L.new(c,bs.inputs['Base Color']);L.new(rr,bs.inputs['Roughness']);L.new(bp.outputs[0],bs.inputs['Normal'])
out=nd('ShaderNodeOutputMaterial');em=nd('ShaderNodeEmission')
cc=nd('ShaderNodeCombineColor');L.new(AO,cc.inputs[0]);L.new(rr,cc.inputs[1])
if FAM=='iron':L.new(hotm,cc.inputs[2])
if FAM=='slag':L.new(bare,cc.inputs[2]);L.new(mth('SUBTRACT',rr,mth('MULTIPLY',bare,.22)),cc.inputs[1]);bs.inputs['Metallic'].default_value=.6
for o in H:o.data.materials.clear();o.data.materials.append(M);[setattr(p,'use_smooth',True) for p in o.data.polygons]
# ---- low, unwrapped, atlased, baked from the high one
LM=bpy.data.materials.new('low');LM.use_nodes=True;ln=LM.node_tree;im=ln.nodes.new('ShaderNodeTexImage');ln.nodes.active=im
low=[]
for i,o in enumerate(H):
    q=link(o.data.copy(),'low%d'%i);q.data.materials.clear();q.data.materials.append(LM);bpy.ops.object.select_all(action='DESELECT');q.select_set(True);vl.objects.active=q
    T=1500;d=q.modifiers.new('d','DECIMATE');d.ratio=T/(len(q.data.polygons)*2);bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.01);bpy.ops.object.mode_set(mode='OBJECT')
    nx=3 if len(H)>4 else 2;ny=2;uv=q.data.uv_layers.active
    for l in uv.data:l.uv=((l.uv.x*.985+.0075+i%nx)/nx,(l.uv.y*.985+.0075+i//nx)/ny)
    low.append(q);print(q.name,'tris',len(q.data.polygons))
sc.render.engine='CYCLES';sc.cycles.use_denoising=False;sc.render.bake.margin=5
S=(1536,1024) if FAM in('rock','lava','mars','slag','knot') else (1024,1024)
def bake(nm,spp,typ,src,**k):
    t=time.time();img=bpy.data.images.new(nm,S[0],S[1],float_buffer=True);img.colorspace_settings.name='Non-Color';im.image=img;sc.cycles.samples=spp
    if src is None:L.new(bs.outputs[0],out.inputs[0])
    else:L.new(src,em.inputs[0]);L.new(em.outputs[0],out.inputs[0])
    for i,(h,l) in enumerate(zip(H,low)):
        for x in H+low:x.hide_render=x not in(h,l)
        bpy.ops.object.select_all(action='DESELECT');h.select_set(True);l.select_set(True);vl.objects.active=l
        bpy.ops.object.bake(type=typ,use_selected_to_active=True,cage_extrusion=.09,max_ray_distance=.25,use_clear=(i==0),**k)
    a=np.empty(S[0]*S[1]*4,np.float32);img.pixels.foreach_get(a);np.save(f'/home/claude/vec/r_{FAM}_{nm}.npy',a.reshape(S[1],S[0],4)[::-1,:,:3].astype(np.float16));print(nm,round(time.time()-t),'s',flush=True)
bake('color',8,'EMIT',c);bake('orm',32,'EMIT',cc.outputs[0]);bake('normal',6,'NORMAL',None,normal_space='TANGENT')
G={}
for i,q in enumerate(low):
    me=q.data
    for p in me.polygons:p.use_smooth=True
    me.calc_loop_triangles();n=len(me.loops);vi=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',vi);cv=np.array([v.co[:] for v in me.vertices],np.float32);no=np.empty(n*3,np.float32);me.corner_normals.foreach_get('vector',no);u=np.empty(n*2,np.float32);me.uv_layers.active.data.foreach_get('uv',u);t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',t)
    G[f'co{i}']=cv[vi];G[f'no{i}']=no.reshape(-1,3);G[f'uv{i}']=u.reshape(-1,2);G[f'tri{i}']=t
np.savez(f'/home/claude/vec/r_{FAM}.npz',n=len(low),names=np.array([o.name for o in H]),**G)
for x in low:x.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/vec/{FAM}s.blend')
# a look at the high ones
for x in H:x.hide_render=False
L.new(bs.outputs[0],out.inputs[0])
for i,o in enumerate(H):o.location=((i-(len(H)-1)/2)*2.75,0,0);o.rotation_euler=(.4,.3*i,.7*i)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.014,.02,1)
l=bpy.data.lights.new('s','SUN');l.energy=4;l.angle=.01;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);lo.rotation_euler=(Vector((-.6,.5,-.62))).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=len(H)*2.8;ca=bpy.data.objects.new('c',cam);sc.collection.objects.link(ca);ca.location=(0,-12,0);ca.rotation_euler=(math.pi/2,0,0);sc.camera=ca
sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x=1600;sc.render.resolution_y=int(1600/len(H));sc.view_settings.view_transform='Standard';sc.render.filepath=f'/home/claude/vec/pr_{FAM}.jpg';sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
