import bpy,sys,time,math,numpy as np
W=sys.argv[1]
sys.path.insert(0,'/home/claude/vec')
bpy.ops.wm.open_mainfile(filepath=f'/home/claude/vec/{W}.blend')
import mats,cfg;R=mats.build(**cfg.CF[W][0])
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False;sc.render.bake.margin=6;sc.cycles.max_bounces=3
ob=bpy.data.objects['VECTOR'];ob.data.uv_layers.active=ob.data.uv_layers['atlas'];ob.data.uv_layers['atlas'].active_render=True
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
LAMP=None
def target(im):
    for d in R.values():
        n=d['nt'].nodes.get('BK') or d['nt'].nodes.new('ShaderNodeTexImage');n.name='BK';n.image=im;d['nt'].nodes.active=n
def bake(name,size,spp,typ,key=None,**kw):
    t=time.time();im=bpy.data.images.new(name,size,size,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';target(im);sc.cycles.samples=spp
    for d in R.values():
        nt=d['nt']
        if key:
            e=nt.nodes.get('EM') or nt.nodes.new('ShaderNodeEmission');e.name='EM';nt.links.new(d[key],e.inputs[0]);nt.links.new(e.outputs[0],d['out'].inputs[0])
        else:nt.links.new((LAMP if d is R.get('lamp') and LAMP else d['bsdf']).outputs[0],d['out'].inputs[0])
    bpy.ops.object.bake(type=typ,**kw)
    a=np.empty(size*size*4,np.float32);im.pixels.foreach_get(a);np.save(f'/home/claude/vec/b_{W}_{name}.npy',a.reshape(size,size,4)[::-1,:,:3].astype(np.float16));print(name,round(time.time()-t),'s',flush=True)
S=2048
bake('color',S,8,'EMIT','color')
bake('orm',S,24,'EMIT','orm')
bake('heat',S,4,'EMIT','heat')
bake('normal',S,8,'NORMAL',normal_space='TANGENT')
# the fire's own light, thrown back on the machine: plumes as lamps, white hull
for d in R.values():
    b=d['bsdf']
    for s in('Base Color','Roughness','Metallic'):
        for l in list(b.inputs[s].links):d['nt'].links.remove(l)
    b.inputs['Base Color'].default_value=(.8,.8,.8,1);b.inputs['Roughness'].default_value=1;b.inputs['Metallic'].default_value=0
fm=bpy.data.materials.new('fire');fm.use_nodes=True;nt=fm.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);e.inputs[1].default_value=3
def cone(x,y,z,r,L):
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=.02,depth=L,location=(x,y,z+L/2));bpy.context.active_object.data.materials.append(fm)
if 'lamp' in R:
    d=R['lamp'];nt=d['nt'];e2=nt.nodes.new('ShaderNodeEmission');e2.inputs[1].default_value={'pendulum':9,'sail':10,'trawler':4,'phonon':5,'miser':7,'meissner':4}[W];LAMP=e2
if W=='pendulum':
    e.inputs[1].default_value=7;bpy.ops.mesh.primitive_torus_add(major_radius=1.02,minor_radius=.012,location=(0,0,.44));bpy.context.active_object.data.materials.append(fm)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.02,minor_radius=.012,location=(0,0,-.44));bpy.context.active_object.data.materials.append(fm)
if W=='trawler':
    e.inputs[1].default_value=2.2;cone(0,.1,2.9,.20,2.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.16,depth=1.3,location=(0,.1,-1.9));bpy.context.active_object.data.materials.append(fm)
if W=='phonon':      # its own warmth, coming through the crystal
    e.inputs[1].default_value=2.6
    for z in(-.75,-.2,.35):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.30,location=(0,0,z));bpy.context.active_object.data.materials.append(fm)
if W=='miser':
    e.inputs[1].default_value=2.4;cone(0,0,2.66,.22,1.7)
if W=='meissner':
    e.inputs[1].default_value=3.2;bpy.ops.mesh.primitive_torus_add(major_radius=1.585,minor_radius=.012,location=(0,0,0),major_segments=96);bpy.context.active_object.data.materials.append(fm)
    cone(0,-1.9,2.45,.22,1.8)
if W=='sail':
    e.inputs[1].default_value=1.0;bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.94,.45));p=bpy.context.active_object;p.scale=(6.8,2.7,1);p.data.materials.append(fm)
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
for d in R.values():
    if d is R.get('lamp'):
        nt=d['nt'];
bake('fire',1024,56,'DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
# geometry, deduped
me=ob.data;me.calc_loop_triangles();n=len(me.loops)
co=np.array([v.co[:] for v in me.vertices],np.float32);vi=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',vi)
no=np.empty(n*3,np.float32);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)
uv=np.empty(n*2,np.float32);me.uv_layers['atlas'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',t)
pt=np.empty(len(me.polygons),np.int32);me.attributes['part'].data.foreach_get('value',pt);lt=np.empty(len(me.loop_triangles),np.int32);me.loop_triangles.foreach_get('polygon_index',lt)
np.savez(f'/home/claude/vec/geo_{W}.npz',co=co[vi],no=no,uv=uv,tri=t,part=pt[lt],names=np.array(ob['parts'].split(',')));print('done')
