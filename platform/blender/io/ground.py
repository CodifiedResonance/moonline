# Venus, lit the way Venus is lit: by the whole sky at once, no sun in it, no shadow with an edge. seen from straight above, once for depth and once for light.
import bpy,sys,math,time,numpy as np
from mathutils import Vector,Matrix,noise
FAM=sys.argv[1];RES=int(sys.argv[2]);SPP=int(sys.argv[3]);S=96.0;R=np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;D=bpy.data
z=np.load(f'/home/claude/vec/lava/{FAM}.npz')['h'];N=z.shape[0];pad=N//10;n=N+2*pad
H=np.take(np.take(z,np.arange(-pad,N+pad),0,mode='wrap'),np.arange(-pad,N+pad),1,mode='wrap');c=(np.arange(n)-pad)*(S/N)
X,Y=np.meshgrid(c,c);co=np.stack([X,Y,H],-1).reshape(-1,3).astype(np.float32)
i=np.arange(n*n).reshape(n,n);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
me=D.meshes.new('ground');me.vertices.add(n*n);me.vertices.foreach_set('co',co.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32));me.update();del co,q,X,Y
G=D.objects.new('ground',me);sc.collection.objects.link(G)
mat=D.materials.new('rock');mat.use_nodes=True;b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.35,.35,.35,1);b.inputs['Roughness'].default_value=1;me.materials.append(mat)
# loose rock: flat, angular, broken off the edges of the sheets
def rv():
    v=R.normal(0,1,3);return Vector(v/np.linalg.norm(v))
K=[]
for k in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1);o=bpy.context.object;off=rv()*40;cuts=[(rv(),R.uniform(.45,.82)) for _ in range(13)]
    for v in o.data.vertices:
        p=v.co.copy();p*=1+.16*noise.noise(p*1.4+off)
        for a,d in cuts:
            t=p.dot(a)-d
            if t>0:p-=a*t*.97
        p.z*=([.34,.45,.6] if FAM in('loki',) else [.62,.72,.85])[k%3];p+=p.normalized()*.035*noise.noise(p*7+off);v.co=p
    o.data.materials.append(mat);sc.collection.objects.unlink(o);K.append(o.data)
cr=np.load(f'/home/claude/vec/lava/{FAM}.npz');W=cr['crack']+.03 if FAM=='io' else .2+0*cr['soil']
cnt={'crust':2600,'flow':240,'mars':2300,'io':520,'loki':50}[FAM];m=0
while m<cnt:
    a,b2=R.integers(0,N,2)
    if R.uniform()>W[a,b2]:continue
    r=(.12+1.5*R.uniform()**3.8)*(1 if FAM!='flow' else .55);x,y=b2*S/N,a*S/N;t=Matrix.Translation((x,y,float(z[a,b2])+r*.12))@Matrix.Rotation(R.uniform(0,6.28),4,'Z')@Matrix.Rotation(R.normal(0,.22),4,'X')@Matrix.Scale(r,4);k=K[int(R.integers(0,9))];m+=1
    for ax in(-S,0,S):
        for ay in(-S,0,S):
            if -3<x+ax<S+3 and -3<y+ay<S+3:
                o=D.objects.new('r',k);o.matrix_world=Matrix.Translation((ax,ay,0))@t;sc.collection.objects.link(o)
cam=D.objects.new('cam',D.cameras.new('cam'));cam.data.type='ORTHO';cam.data.ortho_scale=S;cam.location=(S/2,S/2,20);cam.data.clip_end=60;sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.max_bounces=5;cy.diffuse_bounces=4;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.04
sc.render.resolution_x=sc.render.resolution_y=RES;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sc.view_settings.view_transform='Raw';sc.render.use_persistent_data=False
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
def go(nm,sky,spp,dn):
    bg.inputs[0].default_value=(sky,sky,sky,1);cy.samples=spp;cy.use_denoising=dn;t=time.time();sc.render.filepath=f'/home/claude/vec/lava/{FAM}_{nm}';bpy.ops.render.render(write_still=True);print(FAM,nm,round(time.time()-t),'s',flush=True)
e=D.materials.new('z');e.use_nodes=True;t=e.node_tree;t.nodes.clear();em=t.nodes.new('ShaderNodeEmission');g=t.nodes.new('ShaderNodeNewGeometry');s=t.nodes.new('ShaderNodeSeparateXYZ');u=t.nodes.new('ShaderNodeOutputMaterial')
t.links.new(g.outputs['Position'],s.inputs[0]);t.links.new(s.outputs[2],em.inputs[0]);t.links.new(em.outputs[0],u.inputs[0]);sc.view_layers[0].material_override=e
# depth may be below nought: that is lost in a colour, so lift it
ad=t.nodes.new('ShaderNodeMath');ad.inputs[1].default_value=5.0;t.links.new(s.outputs[2],ad.inputs[0]);t.links.new(ad.outputs[0],em.inputs[0])
go('z',0,8,False);sc.view_layers[0].material_override=None;go('sky',1,SPP,True)
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/vec/venus-{FAM}.blend',compress=True)
