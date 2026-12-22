# materials: every channel is a node graph, so it can be both rendered and baked
import bpy
CFG=dict(hullA=(.030,.034,.043),hullB=(.062,.066,.076),soot=(1.1,3.0),wear=(.46,.45,.43),zs=lambda M,Z:Z,yc=0.0,bricks=(.86,.36),sootamt=1.0,lit=True)
def build(**over):
    """returns {mat: dict(color,rough,metal,ao,heat sockets, bsdf,out)}"""
    C={**CFG,**over};res={}
    for M in bpy.data.materials:
        if M.name not in('hull','gold','steel','bell','inner','glass','foil','stencil','bone','bronze','lamp'):continue
        M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links;k=M.name
        def n(t,**kw):
            x=N.new(t)
            for a,b in kw.items():
                if a[0]=='i' and a[1:].isdigit():x.inputs[int(a[1:])].default_value=b
                else:setattr(x,a,b)
            return x
        def S(x):return x.outputs[0] if hasattr(x,'outputs') else x
        def put(sock,v):
            if isinstance(v,(int,float)):sock.default_value=v
            elif isinstance(v,tuple):sock.default_value=(*v,1) if len(v)==3 else v
            else:L.new(S(v),sock)
        def math(op,a,b=0,c=None,cl=False):
            x=N.new('ShaderNodeMath');x.operation=op;x.use_clamp=cl;put(x.inputs[0],a);put(x.inputs[1],b)
            if c is not None:put(x.inputs[2],c)
            return x.outputs[0]
        def ss(v,a,b):
            x=N.new('ShaderNodeMapRange');x.interpolation_type='SMOOTHSTEP';put(x.inputs[0],v);x.inputs[1].default_value=a;x.inputs[2].default_value=b;return x.outputs[0]
        def mix(f,a,b):
            x=N.new('ShaderNodeMix');x.data_type='RGBA';put(x.inputs[0],f);put(x.inputs[6],a);put(x.inputs[7],b);return x.outputs[2]
        def mf(f,a,b):
            x=N.new('ShaderNodeMix');x.data_type='FLOAT';put(x.inputs[0],f);put(x.inputs[2],a);put(x.inputs[3],b);return x.outputs[0]
        co=N.new('ShaderNodeTexCoord').outputs['Object'];sep=N.new('ShaderNodeSeparateXYZ');L.new(co,sep.inputs[0]);X,Y,Z=sep.outputs;Zr=Z
        pan=N.new('ShaderNodeUVMap');pan.uv_map='pan';pan=pan.outputs[0]
        def noise(sc,det=4,ro=.55,vec=co,scale=None):
            x=N.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=ro
            v=vec
            if scale:
                m=N.new('ShaderNodeMapping');L.new(vec,m.inputs[0]);m.inputs[3].default_value=scale;v=m.outputs[0]
            L.new(v,x.inputs['Vector']);return x.outputs[0]
        ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=6;ao.inputs['Distance'].default_value=.55;AO=ao.outputs['AO']
        ao2=N.new('ShaderNodeAmbientOcclusion');ao2.samples=5;ao2.inputs['Distance'].default_value=.09;cav=ss(ao2.outputs['AO'],.95,.45)
        bev=N.new('ShaderNodeBevel');bev.samples=5;bev.inputs['Radius'].default_value=.014
        geo=N.new('ShaderNodeNewGeometry')
        dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(bev.outputs[0],dt.inputs[0]);L.new(geo.outputs['Normal'],dt.inputs[1])
        big=noise(1.7,5);med=noise(7,5);fin=noise(38,3);
        scr=noise(9,2,.5,pan,(1.2,26,1));scr=ss(scr,.66,.72)
        edge=math('MULTIPLY',ss(dt.outputs['Value'],.995,.90),ss(med,.40,.62))
        soot=math('MULTIPLY',C['sootamt'],math('MULTIPLY',ss(Zr,*C['soot']),ss(math('ADD',math('MULTIPLY',big,.7),math('MULTIPLY',med,.4)),.42,.72)))
        Y=math('SUBTRACT',Y,C['yc']);Z=C['zs'](math,Z)
        heat=0.0;H=0.0
        if k in('hull','stencil'):
            br=N.new('ShaderNodeTexBrick');L.new(pan,br.inputs[0]);br.inputs['Scale'].default_value=1;br.inputs['Mortar Size'].default_value=.0065;br.inputs['Mortar Smooth'].default_value=.25;br.inputs['Brick Width'].default_value=C['bricks'][0];br.inputs['Row Height'].default_value=C['bricks'][1]
            br.inputs['Color1'].default_value=(0,0,0,1);br.inputs['Color2'].default_value=(1,1,1,1);br.inputs['Mortar'].default_value=(.5,.5,.5,1);br.offset=.37;br.squash=.6;br.squash_frequency=3
            line=br.outputs['Fac'];tone=br.outputs['Color']
            # rivets, just inside each seam
            vo=N.new('ShaderNodeTexVoronoi');mp=N.new('ShaderNodeMapping');L.new(pan,mp.inputs[0]);mp.inputs[3].default_value=(15.0,15.0,15);L.new(mp.outputs[0],vo.inputs['Vector']);vo.inputs['Randomness'].default_value=0;vo.inputs['Scale'].default_value=1
            br2=N.new('ShaderNodeTexBrick');L.new(pan,br2.inputs[0])
            for q in('Scale','Brick Width','Row Height'):br2.inputs[q].default_value=br.inputs[q].default_value
            br2.inputs['Mortar Size'].default_value=.034;br2.offset=.37;br2.squash=.6;br2.squash_frequency=3
            riv=math('MULTIPLY',ss(vo.outputs['Distance'],.17,.11),math('SUBTRACT',br2.outputs['Fac'],line,cl=True))
            tn=N.new('ShaderNodeSeparateColor');L.new(tone,tn.inputs[0]);tone=tn.outputs[0]
            base=mix(tone,C['hullA'],C['hullB']);
            if k=='stencil':base=mix(ss(med,.22,.36),(.12,.115,.11),(.72,.66,.52))
            c=mix(math('MULTIPLY',soot,.75),base,(.022,.018,.016))
            c=mix(math('MULTIPLY',scr,.35),c,(.20,.20,.21))
            wear=math('MULTIPLY',edge,.85);c=mix(wear,c,C['wear'])
            c=mix(math('MULTIPLY',line,.9),c,(.008,.008,.010));c=mix(math('MULTIPLY',riv,.5),c,(.16,.16,.17));c=mix(math('MULTIPLY',cav,.6),c,(.018,.016,.015))
            r=math('ADD',math('ADD',mf(tone,.24,.34),math('MULTIPLY',math('SUBTRACT',med,.5),.28)),math('MULTIPLY',soot,.36));r=mf(line,r,.8);r=mf(wear,r,.38)
            met=math('MULTIPLY',wear,.9)
            h=math('ADD',math('MULTIPLY',line,-1.0),math('ADD',math('MULTIPLY',riv,.30),math('MULTIPLY',big,.35)));h=math('ADD',h,math('MULTIPLY',scr,-.10));bd=.006
        elif k=='gold':
            c=mix(ss(med,.35,.75),(.94,.84,.62),(.80,.66,.44));c=mix(math('MULTIPLY',soot,.55),c,(.30,.20,.12));c=mix(math('MULTIPLY',cav,.8),c,(.12,.08,.05));c=mix(math('MULTIPLY',scr,.4),c,(.98,.93,.80))
            r=math('ADD',math('ADD',.26,math('MULTIPLY',soot,.22)),math('MULTIPLY',math('SUBTRACT',fin,.5),.25));met=1.0
            h=math('ADD',math('MULTIPLY',fin,.25),math('MULTIPLY',scr,-.2));bd=.004;heat=math('MULTIPLY',ss(Z,4.35,4.6),.35)
        elif k in('steel','foil'):
            a=(.40,.39,.38) if k=='steel' else (.34,.27,.17)
            b=(.24,.235,.235) if k=='steel' else (.20,.15,.09)
            c=mix(ss(big,.35,.65),a,b);c=mix(math('MULTIPLY',ss(med,.5,.75),math('MULTIPLY',ss(Z,2.4,3.4),.6)),c,(.36,.25,.15));c=mix(math('MULTIPLY',soot,.55),c,(.035,.03,.028));c=mix(math('MULTIPLY',cav,.8),c,(.02,.018,.017));c=mix(math('MULTIPLY',edge,.6),c,(.66,.64,.60))
            r=math('ADD',math('ADD',.34,math('MULTIPLY',soot,.3)),math('MULTIPLY',math('SUBTRACT',med,.5),.35));met=1.0
            h=math('ADD',math('MULTIPLY',fin,.3),math('MULTIPLY',med,.5 if k=='steel' else 3.0));bd=.004 if k=='steel' else .03
            heat=math('MULTIPLY',ss(Z,3.15,3.35),.25)
        elif k in('bell','inner'):
            R2=math('SQRT',math('ADD',math('MULTIPLY',X,X),math('MULTIPLY',Y,Y)));main=math('LESS_THAN',R2,1.1)
            ang=math('ARCTAN2',Y,X);tub=math('ABSOLUTE',math('SINE',math('MULTIPLY',ang,75)));tub=math('MULTIPLY',tub,math('MULTIPLY',main,ss(Z,3.34,3.44)))
            if k=='bell':
                # metal that has been hot: straw, plum, blue, then bare again
                hz=math('ADD',Z,math('MULTIPLY',math('SUBTRACT',med,.5),.35))
                c=mix(ss(hz,3.3,3.55),(.30,.29,.29),(.44,.36,.24));c=mix(ss(hz,3.6,3.85),c,(.30,.20,.22));c=mix(ss(hz,3.88,4.08),c,(.17,.19,.26));c=mix(ss(hz,4.12,4.4),c,(.25,.235,.22))
                pod=mix(ss(big,.35,.7),(.20,.195,.20),(.11,.105,.105));c=mix(main,pod,c)
                c=mix(math('MULTIPLY',soot,.6),c,(.03,.026,.024));c=mix(math('MULTIPLY',edge,.6),c,(.5,.48,.45));c=mix(math('MULTIPLY',cav,.7),c,(.02,.018,.017))
                r=math('ADD',math('ADD',.36,math('MULTIPLY',soot,.3)),math('MULTIPLY',math('SUBTRACT',med,.5),.3));heat=math('ADD',math('MULTIPLY',math('MULTIPLY',ss(Z,4.1,4.56),main),.40),math('MULTIPLY',math('SUBTRACT',1,main),math('MULTIPLY',ss(Z,2.95,3.24),.4)))
            else:
                c=mix(ss(med,.3,.7),(.055,.048,.044),(.12,.105,.095));r=math('ADD',.55,math('MULTIPLY',math('SUBTRACT',med,.5),.4))
                hm=math('MULTIPLY',ss(Z,4.62,3.45),main);hp=math('MULTIPLY',math('SUBTRACT',1,main),math('MULTIPLY',ss(Z,3.35,2.5),ss(Z,2.0,2.35)))
                heat=math('MULTIPLY',math('ADD',math('MULTIPLY',hm,ss(Z,2.7,2.85)),hp),mf(med,.7,1.1));heat=math('MULTIPLY',heat,math('SUBTRACT',1,math('MULTIPLY',math('SUBTRACT',1,tub),math('MULTIPLY',main,.45))))
            met=.9
            h=math('ADD',math('MULTIPLY',tub,1.0),math('MULTIPLY',fin,.15));bd=.012
        elif k=='bone':
            cr=N.new('ShaderNodeTexVoronoi');cr.feature='DISTANCE_TO_EDGE';cr.inputs['Scale'].default_value=24;L.new(co,cr.inputs['Vector']);crack=math('MULTIPLY',ss(cr.outputs[0],.030,.006),ss(big,.54,.70))
            c=mix(ss(big,.32,.68),(.70,.655,.55),(.52,.47,.37));c=mix(math('MULTIPLY',ss(fin,.55,.8),.35),c,(.40,.35,.27));c=mix(math('MULTIPLY',crack,.5),c,(.12,.09,.06));c=mix(math('MULTIPLY',cav,.85),c,(.10,.075,.05));c=mix(math('MULTIPLY',edge,.55),c,(.86,.83,.74));c=mix(math('MULTIPLY',scr,.25),c,(.30,.25,.19))
            r=math('ADD',.36,math('MULTIPLY',math('SUBTRACT',med,.5),.35));met=0.0
            h=math('ADD',math('MULTIPLY',crack,-.4),math('ADD',math('MULTIPLY',fin,.20),math('MULTIPLY',scr,-.2)));bd=.005
        elif k=='bronze':
            c=mix(ss(big,.35,.68),(.62,.40,.20),(.36,.21,.10));c=mix(math('MULTIPLY',ss(med,.52,.72),.55),c,(.20,.13,.08));c=mix(math('MULTIPLY',cav,.9),c,(.045,.055,.045));c=mix(math('MULTIPLY',edge,.8),c,(.90,.68,.40));c=mix(math('MULTIPLY',scr,.35),c,(.82,.62,.38))
            r=math('ADD',math('ADD',.26,math('MULTIPLY',cav,.35)),math('MULTIPLY',math('SUBTRACT',med,.5),.4));met=1.0
            h=math('ADD',math('MULTIPLY',fin,.25),math('MULTIPLY',scr,-.25));bd=.004
        elif k=='lamp':
            c=(.10,.10,.10);r=.3;met=0.0;h=fin;bd=.001;heat=1.0
        else: # glass
            c=(.012,.013,.016);r=math('ADD',.05,math('MULTIPLY',ss(med,.5,.8),.10));met=0.0;h=big;bd=.0004
        bump=N.new('ShaderNodeBump');bump.inputs['Strength'].default_value=1;bump.inputs['Distance'].default_value=bd;put(bump.inputs['Height'],h)
        bs=N.new('ShaderNodeBsdfPrincipled');put(bs.inputs['Base Color'],c);put(bs.inputs['Roughness'],r);put(bs.inputs['Metallic'],met);L.new(bump.outputs[0],bs.inputs['Normal'])
        out=N.new('ShaderNodeOutputMaterial');L.new(bs.outputs[0],out.inputs[0])
        cc=N.new('ShaderNodeCombineColor');put(cc.inputs[0],AO);put(cc.inputs[1],r);put(cc.inputs[2],met)
        col=c if not isinstance(c,tuple) else mix(0.0,c,c)
        hc=N.new('ShaderNodeCombineColor');put(hc.inputs[1],heat)
        res[k]=dict(M=M,nt=nt,bsdf=bs,out=out,color=col,orm=cc.outputs[0],heat=hc.outputs[0],bump=bump)
    return res
