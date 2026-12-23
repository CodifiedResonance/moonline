# the station: a working deck, thirty years of launches in it, and the gantry you go out under. z up here; the game turns it.
import bpy,math,random,numpy as np,json,struct,time
from mathutils import Vector,Matrix
R=random.Random(4);bpy.ops.wm.read_factory_settings(use_empty=True);D=bpy.data;sc=bpy.context.scene;C=bpy.context
W,L=34.0,30.0;RX=2048;RY=int(RX*L/W)
def mat(n,col,ro=.6):
    m=D.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);m['c']=col;m['r']=ro;return m
M={'pan':mat('pan',(.105,.112,.122),.62),'pan2':mat('pan2',(.078,.084,.094),.55),'pit':mat('pit',(.022,.023,.026),.8),'mark':mat('mark',(.62,.60,.55),.6),'yel':mat('yel',(.55,.33,.05),.6),'steel':mat('steel',(.20,.205,.21),.38),'pad':mat('pad',(.058,.060,.066),.75),'red':mat('red',(.30,.045,.03),.6)}
col=sc.collection;OB=[]
def box(x,y,z,sx,sy,sz,m,bev=.02,rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,rz));o=C.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    o.data.materials.append(M[m]);OB.append(o);return o
def cyl(x,y,z,r,h,m,v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=h,location=(x,y,z));o=C.object;b=o.modifiers.new('b','BEVEL');b.width=min(.012,r*.2);b.segments=2;o.data.materials.append(M[m]);OB.append(o);return o
def tor(r,w,z,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=128,minor_segments=10,location=(0,2,z));o=C.object;o.data.materials.append(M[m]);OB.append(o)
box(0,0,-.35,W,L,.3,'pit',0)
# plates, in a broken bond; some lifted for service and never put back quite level; one row is grating
ys=np.linspace(-L/2,L/2,11);rowH=ys[1]-ys[0]
for j in range(10):
    x=-W/2;y=(ys[j]+ys[j+1])/2
    while x<W/2-.01:
        w=min(R.choice([2.0,2.4,3.0,3.6]),W/2-x);
        if W/2-(x+w)<1.0:w=W/2-x
        cx=x+w/2;gr=(R.random()<.13) or j in(0,) and R.random()<.5
        if gr:
            box(cx,y,-.20,w-.05,rowH-.05,.02,'pit',0)
            n=int((w-.2)/.14)
            for q in range(n):box(x+.12+q*.14,y,-.03,.035,rowH-.2,.06,'steel',.004)
            for q in(-1,0,1):box(cx,y+q*rowH*.32,-.04,w-.16,.05,.05,'steel',.004)
            for s_ in(-1,1):box(cx,y+s_*(rowH/2-.06),-.02,w-.05,.07,.06,'pan2',.01);box(cx+s_*(w/2-.06),y,-.02,.07,rowH-.05,.06,'pan2',.01)
        else:
            z=R.uniform(-.006,.006);o=box(cx,y,-.06+z,w-.045,rowH-.045,.12,R.choice(['pan','pan','pan2']),.018);o.rotation_euler=(R.uniform(-.0012,.0012),R.uniform(-.0012,.0012),0)
            for a in(-1,1):
                for b in(-1,1):
                    cyl(cx+a*(w/2-.13),y+b*(rowH/2-.13),.004+z,.032,.02,'steel',12)
            if R.random()<.30:                    # a hatch, a cleat, a vent
                k=R.random();hx,hy=cx+R.uniform(-.2,.2)*w,y+R.uniform(-.15,.15)*rowH
                if k<.45:
                    box(hx,hy,.004+z,.9,.9,.02,'pan2',.02);box(hx,hy,.016+z,.78,.78,.015,'pan',.015);box(hx+.2,hy,.028+z,.18,.05,.02,'steel',.008)
                elif k<.75:
                    for q in range(7):box(hx-.36+q*.12,hy,.006+z,.05,.6,.02,'pit',0)
                else:cyl(hx,hy,.01+z,.16,.03,'steel');cyl(hx,hy,.03+z,.07,.04,'pit')
        x+=w
# where they stand: a scorched pad, two rings, the numbers
cyl(0,2,.006,5.2,.02,'pad',128);tor(5.2,.05,.012,'steel');tor(4.6,.035,.014,'mark')
for i in range(36):
    a=i/36*6.2832;box(4.9*math.cos(a),2+4.9*math.sin(a),.016,.05,.22 if i%3 else .40,.008,'mark',0,a+1.5708)
for i in range(12):
    a=(i+.5)/12*6.2832;cyl(3.2*math.cos(a),2+3.2*math.sin(a),.016,.09,.03,'steel');
for s_ in(-1,1):
    for q in range(7):box(s_*(2.0),-5.0-q*1.5,.012,.10,.9,.008,'mark',0)        # the way out (toward -y in here... the game's forward)
    for q in range(38):
        o=box(s_*(W/2-.95),-L/2+.4+q*.79,.012,.55,.30,.008,'yel' if q%2 else 'pit',0,.55*s_)
    box(s_*(W/2-1.32),0,.03,.06,L,.05,'steel',.01)
for q in range(17):box(-W/2+1+q*2,-L/2+.55,.012,1.0,.28,.008,'yel' if q%2 else 'pit',0)
def text(t,x,y,s,m,rz=0):
    c=D.curves.new('t','FONT');c.body=t;c.size=s;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.004;o=D.objects.new('t',c);col.objects.link(o);o.location=(x,y,.018);o.rotation_euler=(0,0,rz);o.data.materials.append(M[m]);OB.append(o)
text('01',0,9.6,2.6,'mark',math.pi);text('MOONLINE',-9.6,6.8,1.25,'mark',math.pi);text('KEEP CLEAR OF THRUST',9.6,7.0,.52,'yel',math.pi)
# hoses that have lain there so long they have worn a groove
for k in range(4):
    cu=D.curves.new('h','CURVE');cu.dimensions='3D';sp=cu.splines.new('BEZIER');sp.bezier_points.add(4);x0=R.choice([-1,1])*R.uniform(9,14);y0=R.uniform(-8,10)
    for i,b in enumerate(sp.bezier_points):b.co=(x0+R.uniform(-1.6,1.6),y0+(i-2)*1.7,.05);b.handle_left_type=b.handle_right_type='AUTO'
    cu.bevel_depth=.05;o=D.objects.new('h',cu);col.objects.link(o);o.data.materials.append(M[R.choice(['pit','red'])]);OB.append(o)
# ---- looked at straight down, three ways
cam=D.objects.new('c',D.cameras.new('c'));cam.data.type='ORTHO';cam.data.ortho_scale=W;cam.location=(0,0,10);col.objects.link(cam);sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.resolution_x=RX;sc.render.resolution_y=RY;sc.render.image_settings.file_format='OPEN_EXR';sc.view_settings.view_transform='Raw';sc.cycles.use_denoising=True
def nodes(kind):
    for m in M.values():
        nt=m.node_tree;[nt.nodes.remove(n) for n in list(nt.nodes) if n.type not in('EMISSION','OUTPUT_MATERIAL')];e=[n for n in nt.nodes if n.type=='EMISSION'][0];a=nt.nodes.new;lk=nt.links.new
        def math_(op,x,y=0.0):
            n=a('ShaderNodeMath');n.operation=op;n.use_clamp=False
            for i,v in enumerate((x,y)):
                if isinstance(v,(int,float)):n.inputs[i].default_value=v
                else:lk(v,n.inputs[i])
            return n.outputs[0]
        g=a('ShaderNodeNewGeometry')
        def nz(s,d=4,st=None):
            n=a('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d
            if st:mp=a('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;lk(g.outputs['Position'],mp.inputs[0]);lk(mp.outputs[0],n.inputs['Vector'])
            else:lk(g.outputs['Position'],n.inputs['Vector'])
            return n.outputs[0]
        def ramp(v,a0,a1):
            n=a('ShaderNodeMapRange');lk(v,n.inputs[0]);n.inputs[1].default_value=a0;n.inputs[2].default_value=a1;return n.outputs[0]
        if kind=='color':
            ao=a('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.35;ao.samples=12
            sp=a('ShaderNodeSeparateXYZ');lk(g.outputs['Position'],sp.inputs[0]);dx=sp.outputs[0];dy=math_('SUBTRACT',sp.outputs[1],2.0)
            rr=math_('SQRT',math_('ADD',math_('MULTIPLY',dx,dx),math_('MULTIPLY',dy,dy)))
            soot=math_('MULTIPLY',ramp(math_('ADD',rr,math_('MULTIPLY',nz(.5),5.0)),9.5,3.5),.62)               # burned black round the pad, and thrown back
            tail=math_('MULTIPLY',math_('MULTIPLY',ramp(math_('ADD',math_('ABSOLUTE',dx),math_('MULTIPLY',nz(.7),3.0)),4.2,1.0),ramp(dy,0.0,3.0)),.45)
            wear=ramp(nz(1.6,6),.52,.72);scr=ramp(nz(6,3,(1,.06,1)),.66,.74);scr2=ramp(nz(5,3,(.05,1,1)),.68,.75);grime=ramp(nz(.35,5),.35,.7)
            k=math_('ADD',.72,math_('MULTIPLY',grime,.42));k=math_('ADD',k,math_('MULTIPLY',math_('ADD',scr,scr2),.35));k=math_('SUBTRACT',k,math_('MULTIPLY',wear,.20 if m.name not in('mark','yel') else .55))
            k=math_('MULTIPLY',k,math_('MAXIMUM',.12,math_('SUBTRACT',1.0,math_('ADD',soot,tail))));k=math_('MULTIPLY',k,math_('POWER',ao.outputs['AO'],1.5))
            cc=a('ShaderNodeVectorMath');cc.operation='SCALE';cc.inputs[0].default_value=m['c'];lk(k,cc.inputs['Scale']);lk(cc.outputs[0],e.inputs[0])
        elif kind=='normal':
            bp=a('ShaderNodeBump');bp.inputs['Distance'].default_value=.01;bp.inputs['Strength'].default_value=.55;lk(math_('ADD',nz(2.2,5),math_('MULTIPLY',nz(24,3),.12)),bp.inputs['Height'])
            v=a('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';lk(bp.outputs[0],v.inputs[0]);v.inputs[1].default_value=(.5,.5,.5);v.inputs[2].default_value=(.5,.5,.5);lk(v.outputs[0],e.inputs[0])
        else:
            r=math_('ADD',m['r']-.16,math_('MULTIPLY',nz(1.1,6),.36));r=math_('SUBTRACT',r,math_('MULTIPLY',ramp(nz(6,3,(1,.06,1)),.60,.74),.16));lk(r,e.inputs[0])
def grab(k,spp,dn):
    t=time.time();nodes(k);sc.cycles.samples=spp;sc.cycles.use_denoising=dn;sc.render.filepath=f'/home/claude/vec/st_{k}';bpy.ops.render.render(write_still=True);i=D.images.load(f'/home/claude/vec/st_{k}.exr');a=np.empty(i.size[0]*i.size[1]*4,np.float32);i.pixels.foreach_get(a);np.save(f'st_{k}.npy',a.reshape(i.size[1],i.size[0],4)[::-1,:,:3]);print(k,round(time.time()-t),'s',flush=True)
import os
if not os.path.exists('st_rough.npy'):grab('color',24,True);grab('normal',12,False);grab('rough',6,False)
for o in OB:o.hide_render=True
# ---- the frame: deck edge, legs, gantry. y up/forward swapped at export
G=[]
def add(o):G.append(o);return o
COL={}
def beam(p,q,w,h,c,bev=.03):
    p,q=Vector(p),Vector(q);d=q-p;bpy.ops.mesh.primitive_cube_add(size=1,location=(p+q)/2);o=C.object;o.scale=(w,h,d.length);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    n=max(1,int(d.length/1.6));b=o.modifiers.new('b','BEVEL');b.width=min(bev,w*.25,h*.25);b.segments=1;COL[o.name]=c;return add(o)
def tube(p,q,r,c,v=8):
    p,q=Vector(p),Vector(q);d=q-p;bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d.length,location=(p+q)/2);o=C.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);COL[o.name]=c;return add(o)
g1=(.085,.092,.104);g2=(.15,.155,.165);g3=(.045,.048,.055);yl=(.42,.25,.04);LIT=(9,9,9)
for s_ in(-1,1):
    beam((s_*(W/2+.12),-L/2,-.30),(s_*(W/2+.12),L/2,-.30),.24,.75,g1);tube((s_*(W/2+.30),-L/2,-.25),(s_*(W/2+.30),L/2,-.25),.06,g2)
    for q in range(16):beam((s_*(W/2+.14),-L/2+.5+q*1.93,-.75),(s_*(W/2-2.6),-L/2+.5+q*1.93,-1.9),.14,.22,g3)
    beam((-W/2,s_*(L/2+.10),-.30),(W/2,s_*(L/2+.10),-.30),.24,.75,g1)
for q in(-12,-6,0,6,12):beam((q,-L/2,-1.0),(q,L/2,-1.0),.35,1.1,g3)
YG=-12.0          # the gantry stands at the forward edge
for s_ in(-1,1):
    X=s_*16.4
    legs=[(X-.42,YG-.42),(X+.42,YG-.42),(X-.42,YG+.42),(X+.42,YG+.42)]
    for a,b in legs:beam((a,b,-1.4),(a,b,10.9),.16,.16,g1,.03)
    zs=np.arange(-.0,10.9,1.21)
    for i in range(len(zs)-1):
        z0,z1=zs[i],zs[i+1]
        for (a,b),(c,d) in((legs[0],legs[1]),(legs[2],legs[3]),(legs[0],legs[2]),(legs[1],legs[3])):
            tube((a,b,z0),(c,d,z1) if i%2 else (c,d,z0),.038,g2);tube(((c,d,z0) if i%2 else (a,b,z1)),((a,b,z1) if i%2 else (c,d,z0)),.038,g2)
    beam((X,YG,-1.5),(X,YG,.12),1.35,1.35,g3,.08);beam((X-s_*.78,YG,1.2),(X-s_*.78,YG,2.5),.34,.7,g1);beam((X-s_*.97,YG,1.75),(X-s_*.97,YG,2.25),.03,.36,LIT,0)
    tube((X+s_*.52,YG+.52,0),(X+s_*.52,YG+.52,10.6),.055,g3);tube((X+s_*.52,YG-.52,0),(X+s_*.52,YG-.52,10.6),.04,yl)
    for i in range(24):tube((X+s_*.62,YG-.18,.3+i*.43),(X+s_*.62,YG+.18,.3+i*.43),.018,g2,6)
    beam((X,YG,10.75),(X,YG,11.1),1.2,1.2,g1,.06);tube((X,YG,11.1),(X,YG,12.9),.03,g2);
# the beam: a box truss, with lamps hung under it
for a,b in((-.55,10.1),(.55,10.1),(-.55,11.3),(.55,11.3)):beam((-16.4,YG+a,b),(16.4,YG+a,b),.15,.15,g1)
n=22
for i in range(n):
    x0,x1=-16.4+32.8*i/n,-16.4+32.8*(i+1)/n
    for a in(-.55,.55):tube((x0,YG+a,10.1 if i%2 else 11.3),(x1,YG+a,11.3 if i%2 else 10.1),.04,g2)
    tube((x0,YG-.55,10.1 if i%2 else 11.3),(x0,YG+.55,10.1 if i%2 else 11.3),.035,g2);tube((x0,YG-.55,11.3),(x1,YG+.55,11.3),.03,g2)
beam((-16,YG,11.42),(16,YG,11.42),.7,.04,g3,0);tube((-16,YG+.2,10.25),(16,YG+.2,10.25),.06,g3);tube((-16,YG-.15,10.25),(16,YG-.15,10.25),.045,yl)
for x in(-10.5,-3.5,3.5,10.5):
    beam((x,YG+.70,9.92),(x,YG+.70,10.30),.75,.30,g3,.04);beam((x,YG+.70,9.90),(x,YG+.70,9.93),.62,.20,LIT,0)
beam((0,YG+.95,10.35),(0,YG+.95,11.25),5.6,.10,g3,.03)
def sign(t,x,z,s):
    c=D.curves.new('s','FONT');c.body=t;c.size=s;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.01;c.resolution_u=3;c.space_character=1.5;o=D.objects.new('s',c);col.objects.link(o);o.location=(x,YG+1.22,z);o.rotation_euler=(math.pi/2,0,math.pi);C.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');o=C.object;COL[o.name]=LIT;add(o)
sign('MOONLINE  01',0,10.80,.42)
# join, shade each corner by how shut in it is
bpy.ops.object.select_all(action='DESELECT')
for o in G:
    C.view_layer.objects.active=o;o.select_set(True)
    for m in list(o.modifiers):
        if m.width<=1e-6:o.modifiers.remove(m);continue
        bpy.ops.object.modifier_apply(modifier=m.name)
    c=COL[o.name];at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');at.data.foreach_set('color',list((*c,1))*len(o.data.vertices));o.select_set(False)
for o in G:o.select_set(True)
C.view_layer.objects.active=G[0];bpy.ops.object.join();S=C.object;me=S.data
import bmesh
bm=bmesh.new();bm.from_mesh(me)
long=[e for e in bm.edges if e.calc_length()>2.2]
for _ in range(3):
    long=[e for e in bm.edges if e.calc_length()>2.2]
    if not long:break
    bmesh.ops.subdivide_edges(bm,edges=long,cuts=1)
bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);cl=np.empty(len(me.vertices)*4,np.float32);me.color_attributes['Col'].data.foreach_get('color',cl);cl=cl.reshape(-1,4)[:,:3]
from mathutils.bvhtree import BVHTree
me.calc_loop_triangles();tri=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3)
bv=BVHTree.FromPolygons([Vector(c) for c in co],[tuple(int(q) for q in t) for t in tri])
p=co[tri];fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);ln=np.linalg.norm(fn,axis=1);ok=ln>1e-7;tri=tri[ok];p=p[ok];fn=(fn[ok].T/ln[ok]).T
g=np.random.default_rng(1);dirs=g.standard_normal((22,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
key={};V=[];N=[];K=[];I=[]
for t in range(len(tri)):
    for k in range(3):
        v=int(tri[t,k]);n=fn[t];kk=(tuple(np.round(co[v],3)),tuple(np.round(n,2)),tuple(np.round(cl[v],2)))
        if kk not in key:
            o=Vector(co[v])*.94+Vector(p[t].mean(0))*.06+Vector(n)*.012;h=0
            for d in dirs:
                dd=d if d@n>0 else -d;hit=bv.ray_cast(o,Vector(dd),2.4);h+=1 if hit[0] is None else min(1,hit[3]/2.4)*.7
            key[kk]=len(V);V.append(co[v]);N.append(n);c=cl[v];K.append(c if c[0]>1 else c*(h/len(dirs))**1.2*(.86+.28*g.random()))
        I.append(key[kk])
V=np.array(V);N=np.array(N);K=np.array(K);print('frame verts',len(V),'tris',len(I)//3)
V=np.stack([-V[:,0],V[:,2],V[:,1]],1);N=np.stack([-N[:,0],N[:,2],N[:,1]],1);I=np.array(I)       # up is y; turned about, not mirrored
lit=(K[:,0]>1)
if len(V)%2:V=np.append(V,V[-1:],0);N=np.append(N,N[-1:],0);K=np.append(K,K[-1:],0);lit=np.append(lit,lit[-1])
i32=len(V)>65535;s=20/32767;q=np.clip(np.sqrt(np.clip(K,0,1)),0,1)*255
hd=json.dumps(dict(nv=len(V),ni=len(I),i32=bool(i32),s=s)).encode();hd+=b' '*(-(4+len(hd))%4)
cc=np.concatenate([q,np.where(lit,255,0)[:,None]],1).astype(np.uint8)
raw=struct.pack('<I',len(hd))+hd+cc.tobytes()+I.astype('<u4' if i32 else '<u2').tobytes();raw+=b'\0'*(-len(raw)%4)
raw+=np.round(V/s).astype('<i2').tobytes()+np.round(N*127).astype('i1').tobytes()
open('site/machines/station.bin','wb').write(raw);print('KB',len(raw)//1024)
from PIL import Image
def srgb(a):a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def im(a):return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
c=im(srgb(np.load('st_color.npy')));n=im(np.load('st_normal.npy'));r=np.load('st_rough.npy')[...,0];r=im(np.stack([r*0+1,r,r*0+.35],-1))
c.save('stc.jpg',quality=92)
for x,nm,ql in((c,'color',86),(r,'orm',78),(n,'normal',88)):
    x=x.resize((2048,2048),Image.LANCZOS);x.save(f'site/machines/station-{nm}.webp',quality=ql,method=6);x.resize((1024,1024),Image.BOX).save(f'site/machines/station-{nm}-1k.webp',quality=ql,method=6)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/vec/station.blend')
