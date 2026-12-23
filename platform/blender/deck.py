# the top of the sky under Ironlight. a tile of cloud built the way cloud builds: heaps on heaps on heaps, thousands of them, over a floor that is bright because it is deeper.
# lit in Cycles five ways, straight down, and put back together in flight. the tile meets itself at every edge.
import bpy,sys,math,numpy as np,time
from mathutils import Vector,noise,Matrix
R=np.random.default_rng(9)
RES=int(sys.argv[1]);SPP=int(sys.argv[2]);OUT=sys.argv[3];ONLY=sys.argv[4].split(',') if len(sys.argv)>4 else None
S=10.0
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;D=bpy.data
# ---- a field that wraps: how high the deck stands, and where it is torn
N=256
def wrap(beta,seed,lo=1,hi=40):
    r=np.random.default_rng(seed);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);q=np.hypot(kx,ky);a=np.where((q>=lo)&(q<=hi),1/np.maximum(q,1)**beta,0)
    f=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*a));return (f-f.mean())/f.std()
w1=wrap(1.6,3,1,12);w2=wrap(1.5,8,2,24);rift=np.abs(wrap(1.9,21,1,14))         # rifts run where a field crosses nothing: long, joined, branching
rift=np.clip((rift-.17)/.50,0,1);rift=rift*rift*(3-2*rift)
# the big heaps: each its own height, so the skyline is never level
def cells(n,seed):
    r=np.random.default_rng(seed);p=r.uniform(0,N,(n,2));h=r.uniform(0,1,n);y,x=np.mgrid[0:N,0:N];best=np.full((N,N),9e9);second=best.copy();hh=np.zeros((N,N))
    for (a,b),q in zip(p,h):
        dx=(x-a+N/2)%N-N/2;dy=(y-b+N/2)%N-N/2;d=np.hypot(dx+w1*5,dy*1.25+w2*5);m=d<best;second=np.where(m,best,np.minimum(second,d));best=np.where(m,d,best);hh=np.where(m,q,hh)
    e=np.clip((second-best)/(N/np.sqrt(n)*.62),0,1);return np.sqrt(e*(2-e)),hh
c1,h1=cells(26,5);c2,h2=cells(150,6)
calm=np.clip(.5-.75*w1,0,1)                          # and some of it lies flat, like a sheet pulled over whatever is under it
H=.06+rift*(.40+(1-calm*.7)*(c1*(.10+.42*h1)+.16*c2*h2))
def F(f,x,y):
    x=(x/S%1)*N;y=(y/S%1)*N;i=int(x);j=int(y);u=x-i;v=y-j;a=f[j%N,i%N];b=f[j%N,(i+1)%N];c=f[(j+1)%N,i%N];d=f[(j+1)%N,(i+1)%N];return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
# ---- puffs
def puff(k,sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);o=bpy.context.object;off=Vector((k*7.3,k*3.1,k*5.7))
    for v in o.data.vertices:
        p=v.co.copy();n=p.normalized();b=abs(noise.noise(p*2.1+off))*.34+abs(noise.noise(p*4.6+off))*.19+abs(noise.noise(p*9.7+off))*.09+abs(noise.noise(p*19+off))*.045
        v.co=n*(.80+b*1.05+.16*noise.noise(p*1.1+off))
    for f in o.data.polygons:f.use_smooth=True
    return o
P=[puff(i,6) for i in range(5)]+[puff(i+20,4) for i in range(4)]
mat=D.materials.new('cloud');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();a=nt.nodes.new
o=a('ShaderNodeOutputMaterial');mx=a('ShaderNodeMixShader');d=a('ShaderNodeBsdfDiffuse');t=a('ShaderNodeBsdfTranslucent');mx.inputs[0].default_value=.30
for q in(d,t):q.inputs[0].default_value=(.80,.80,.80,1)
nt.links.new(d.outputs[0],mx.inputs[1]);nt.links.new(t.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
col=D.collections.new('tile');sc.collection.children.link(col)
for p in P:p.data.materials.append(mat)
I=[[] for _ in P]
def put(k,c,r):
    q=Matrix.Translation(c)@Matrix(((1,0,0),(0,1,0),(0,0,.82))).to_4x4()@(Matrix.Rotation(R.uniform(0,6.28),4,'Z')@Matrix.Rotation(R.uniform(-.9,.9),4,'X'))@Matrix.Scale(r,4);I[k].append(q)
cnt=0
for lv,(n,rl,rh) in enumerate(((620,.30,.58),(1700,.15,.30),(4800,.07,.15),(9500,.03,.07),(15000,.013,.032))):
    for _ in range(n):
        x,y=R.uniform(0,S,2);h=F(H,x,y);g=F(rift,x,y)
        q=F(calm,x,y)
        if g<(.16,.10,.05,.03,.05)[lv] or (lv>1 and R.uniform()<q*.85):continue
        r=R.uniform(rl,rh)*(.45+.55*g)
        # it sits so its top is about at the field; small ones ride on the big and stand proud
        z=h-r*.80+(R.normal(0,.05)+.03*min(lv,3))*g*(1-.6*q)
        put(int(R.integers(0,5)) if lv<2 else 5+int(R.integers(0,4)),Vector((x,y,z)),r);cnt+=1
print('puffs',cnt,flush=True)
# instance on faces: one carrier mesh per puff kind, tiled so light crosses the edges
import bmesh
for k,L in enumerate(I):
    if not L:continue
    for ti in(-1,0,1):
        pass
    me=D.meshes.new(f'c{k}');V=[];Fc=[]
    for m in L:
        for tx in(-1,0,1):
            for ty in(-1,0,1):
                c=m.translation
                if not(-1.6<c.x+tx*S<S+1.6 and -.8<c.y+ty*S<S+2.6):continue
                r=m.to_scale().x;q=Matrix.Translation((tx*S,ty*S,0))@m
                b=len(V);e=.5
                V+=[q@Vector(p) for p in((-e,-e,0),(e,-e,0),(e,e,0),(-e,e,0))];Fc.append((b,b+1,b+2,b+3))
    me.from_pydata(V,[],Fc);car=D.objects.new(f'car{k}',me);sc.collection.objects.link(car)
    P[k].parent=car;car.instance_type='FACES';car.use_instance_faces_scale=True;car.instance_faces_scale=1.0;car.show_instancer_for_render=False
    print(k,len(Fc),flush=True)
# ---- the floor: deeper, so hotter
bpy.ops.mesh.primitive_plane_add(size=S*1.8,location=(S/2,S/2,.02));fl=bpy.context.object;fm=D.materials.new('deep');fm.use_nodes=True;ft=fm.node_tree;em=ft.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=1
ft.nodes.clear();em=ft.nodes.new('ShaderNodeEmission');oo=ft.nodes.new('ShaderNodeOutputMaterial');ft.links.new(em.outputs[0],oo.inputs[0]);fl.data.materials.append(fm)
# ---- eye
cam=D.objects.new('cam',D.cameras.new('cam'));cam.data.type='ORTHO';cam.data.ortho_scale=S;cam.location=(S/2,S/2,5);cam.data.clip_end=20;sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SPP;cy.use_denoising=True;cy.max_bounces=10;cy.diffuse_bounces=9;cy.transmission_bounces=6;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03
sc.render.resolution_x=sc.render.resolution_y=RES;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';sc.view_settings.view_transform='Raw';sc.render.use_persistent_data=True
wd=D.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background']
sun=D.objects.new('sun',D.lights.new('sun','SUN'));sun.data.angle=math.radians(16);sc.collection.objects.link(sun)
def go(n,sky,glow,el=None):
    if ONLY and n not in ONLY:return
    bg.inputs[0].default_value=(sky,sky,sky,1);em.inputs[1].default_value=glow;sun.hide_render=el is None;sun.data.energy=math.pi
    if el is not None:sun.rotation_euler=(-(math.pi/2-math.radians(el)),0,0)      # it is always ahead: +Y here is the way you fly
    t0=time.time();sc.render.filepath=f'{OUT}_{n}';sc.view_layers[0].use_pass_z=False;bpy.ops.render.render(write_still=True);print(n,round(time.time()-t0),'s',flush=True)
def depth():
    if ONLY and 'z' not in ONLY:return
    m=D.materials.new('z');m.use_nodes=True;n=m.node_tree;n.nodes.clear();e=n.nodes.new('ShaderNodeEmission');g=n.nodes.new('ShaderNodeNewGeometry');s=n.nodes.new('ShaderNodeSeparateXYZ');q=n.nodes.new('ShaderNodeOutputMaterial')
    n.links.new(g.outputs['Position'],s.inputs[0]);n.links.new(s.outputs[2],e.inputs[0]);n.links.new(e.outputs[0],q.inputs[0]);sc.view_layers[0].material_override=m;k=cy.samples,cy.use_denoising;cy.samples=16;cy.use_denoising=False;go('z',0,0);cy.samples,cy.use_denoising=k;sc.view_layers[0].material_override=None
depth();go('glow',0,1);go('sky',1,0);go('s1',0,0,3);go('s2',0,0,11);go('s3',0,0,32)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/vec/deck.blend')
