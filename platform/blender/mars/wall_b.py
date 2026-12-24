import bpy,sys,time,numpy as np
SPP=int(sys.argv[1]);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;D=bpy.data
Z=-np.load('/home/claude/vec/mars/wall.npz')['D'];NH,W=Z.shape;pad=64;X=(np.arange(W+2*pad)-pad+.5)/8;Y=-4+(np.arange(NH)+.5)/8;H=np.hstack([Z[:,-pad:],Z,Z[:,:pad]])
Y=np.concatenate([[-24,-4.2],Y,[60.2,61]]);H=np.vstack([H[:1]*0+16,H[:1],H,H[-1:],H[-1:]-40])     # the floor in front, the plain behind
n,m=H.shape;co=np.stack([*np.meshgrid(X,Y),H],-1).astype(np.float32).reshape(-1);i=np.arange(n*m,dtype=np.int32).reshape(n,m);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1)
me=D.meshes.new('wall');me.vertices.add(n*m);me.vertices.foreach_set('co',co);me.loops.add(q.size);me.loops.foreach_set('vertex_index',q);me.polygons.add(q.size//4);me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32));me.update()
o=D.objects.new('wall',me);sc.collection.objects.link(o);mt=D.materials.new('r');mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.34,.34,.34,1);b.inputs['Roughness'].default_value=1;me.materials.append(mt)
cam=D.objects.new('c',D.cameras.new('c'));cam.data.type='ORTHO';cam.data.ortho_scale=512;cam.location=(256,28,60);cam.data.clip_end=200;sc.collection.objects.link(cam);sc.camera=cam
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];g=t.nodes.new('ShaderNodeNewGeometry');s=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP'
tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs[1],r.inputs[0])
for k,v in zip(range(1,5),(-.05,.35,.16,1.)):r.inputs[k].default_value=v                     # sky above, the far wall below it, the floor below that
t.links.new(r.outputs[0],bg.inputs[0])
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SPP;cy.diffuse_bounces=3;cy.max_bounces=4;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;cy.use_denoising=True
sc.render.resolution_x=4096;sc.render.resolution_y=512;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sc.view_settings.view_transform='Raw';sc.render.filepath='/home/claude/vec/mars/wall_sky';T=time.time();bpy.ops.render.render(write_still=True);print('sky',round(time.time()-T),'s')
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/vec/mars-wall.blend',compress=True)
