# VECTOR, modelled in Blender, in the game's own axes: -z is forward, +y is up.
import bpy, math, numpy as np, random
from math import pi, sin, cos, sqrt
from mathutils import Vector, Matrix
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS=['hull','gold','steel','bell','inner','glass','foil','stencil']
for m in MATS: bpy.data.materials.new(m)
WEIGHT=dict(hull=1.0,gold=1.1,steel=1.25,bell=1.5,inner=1.1,glass=.6,foil=.8,stencil=1.2)
parts=[]
def mk(name,V,F,P,mat,smooth=35,weight=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.update()
    pu=me.uv_layers.new(name='pan')
    if P is not None:
        for poly,uvs in zip(me.polygons,P):
            for li,uv in zip(poly.loop_indices,uvs): pu.data[li].uv=uv
    else:
        for poly in me.polygons:
            n=poly.normal; ax=max(range(3),key=lambda i:abs(n[i]))
            for li in poly.loop_indices:
                c=me.vertices[me.loops[li].vertex_index].co
                pu.data[li].uv=[(c.z,c.y),(c.z,c.x),(c.x,c.y)][ax]
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(bpy.data.materials[mat]); ob['w']=weight or WEIGHT[mat]; ob['sm']=smooth
    parts.append(ob); return ob
def loft(name,rings,mat,closed_ends=(False,False),smooth=35,flip=False,puv=None,weight=None):
    n=len(rings[0]); V=[p for r in rings for p in r]; F=[];P=[]
    arc=[]
    for r in rings:
        a=[0]
        for i in range(n): a.append(a[-1]+(Vector(r[(i+1)%n])-Vector(r[i])).length)
        arc.append(a)
    ax=[0]
    for k in range(len(rings)-1): ax.append(ax[-1]+sum((Vector(rings[k+1][i])-Vector(rings[k][i])).length for i in range(0,n,max(1,n//8)))/len(range(0,n,max(1,n//8))))
    mid=max(a[-1] for a in arc)
    for k in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n
            f=[k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i]
            u=[(ax[k],i/n*mid),(ax[k],(i+1)/n*mid),(ax[k+1],(i+1)/n*mid),(ax[k+1],i/n*mid)]
            if flip: f=f[::-1];u=u[::-1]
            F.append(f);P.append(u)
    for e,k in ((0,0),(1,len(rings)-1)):
        if closed_ends[e]:
            c=sum((Vector(p) for p in rings[k]),Vector())/n; V.append(tuple(c)); ci=len(V)-1
            for i in range(n):
                f=[k*n+(i+1)%n,k*n+i,ci] if (e==0)!=flip else [k*n+i,k*n+(i+1)%n,ci]
                F.append(f);P.append([(V[q][0],V[q][1]) for q in f])
    return mk(name,V,F,P,mat,smooth,weight)
# ring around z; order gives outward normals when z increases
def ring(z,rx,ry=None,cx=0,cy=0,e=2.0,seg=48,ph=0):
    ry=rx if ry is None else ry; o=[]
    for i in range(seg):
        a=2*pi*i/seg+ph; c,s=cos(a),sin(a)
        o.append((cx+rx*math.copysign(abs(c)**(2/e),c),cy+ry*math.copysign(abs(s)**(2/e),s),z))
    return o
def lathe(name,prof,mat,cx=0,cy=0,seg=48,smooth=35,flip=False,ends=(False,False),weight=None):
    return loft(name,[ring(z,r,None,cx,cy,2,seg) for z,r in prof],mat,ends,smooth,flip,weight=weight)
def band(name,z,r,w,h,mat='gold',cx=0,cy=0,seg=64,c=.35):
    b=min(w,h)*c
    return lathe(name,[(z-w/2,r-h*.3),(z-w/2,r+h-b),(z-w/2+b,r+h),(z+w/2-b,r+h),(z+w/2,r+h-b),(z+w/2,r-h*.3)],mat,cx,cy,seg,28)
def box(name,c,s,mat,bev=.012,rot=None,smooth=30):
    x,y,z=[q/2 for q in s]
    V=[Vector((sx*x,sy*y,sz*z)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    if rot is not None: V=[rot@v for v in V]
    V=[v+Vector(c) for v in V]
    F=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
    ob=mk(name,V,F,None,mat,smooth)
    if bev:
        m=ob.modifiers.new('b','BEVEL');m.width=bev;m.segments=2;m.limit_method='ANGLE'
    return ob
def catmull(pts,n=8):
    P=[Vector(p) for p in pts];P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for k in range(1,len(P)-2):
        for i in range(n):
            t=i/n;a,b,c,d=P[k-1],P[k],P[k+1],P[k+2]
            o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(P[-2]);return o
def tube(name,pts,r,mat='steel',seg=10,n=7,smoothpath=True,weight=None):
    Q=catmull(pts,n) if smoothpath and len(pts)>2 else [Vector(p) for p in pts]
    T=(Q[1]-Q[0]).normalized(); N=T.orthogonal().normalized(); R=[]
    for i,q in enumerate(Q):
        t=((Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)])).normalized()
        N=(N-t*N.dot(t)).normalized();B=t.cross(N)
        R.append([tuple(q+N*cos(2*pi*k/seg)*r+B*sin(2*pi*k/seg)*r) for k in range(seg)])
    return loft(name,R,mat,(True,True),40,flip=False,weight=weight)
def rod(name,a,b,r,mat='steel',seg=12,**k): return tube(name,[a,b],r,mat,seg,1,False,**k)

# ---------------- fuselage
ST=[(-4.72,.04,.04,-.02,2),(-4.62,.10,.10,-.02,2),(-4.40,.185,.18,-.01,2),(-4.05,.29,.28,0,2.05),(-3.60,.395,.385,0,2.1),(-3.17,.465,.455,0,2.15),
    (-3.05,.475,.465,0,2.2),(-2.4,.60,.54,0,2.35),(-1.6,.735,.62,0,2.5),(-.8,.85,.69,0,2.6),(0,.93,.75,0,2.65),(.8,.98,.80,0,2.6),(1.6,.99,.84,0,2.5),(2.2,.965,.86,0,2.35),(2.52,.93,.86,0,2.2),(2.60,.895,.835,0,2.15)]
def hullat(z):
    for a,b in zip(ST,ST[1:]):
        if a[0]<=z<=b[0]:
            t=(z-a[0])/(b[0]-a[0]);return [a[i]+(b[i]-a[i])*t for i in range(5)]
    return ST[-1]
def onhull(z,ang,off=0):
    _,rx,ry,cy,e=hullat(z);c,s=cos(ang),sin(ang)
    x=rx*math.copysign(abs(c)**(2/e),c);y=cy+ry*math.copysign(abs(s)**(2/e),s)
    n=Vector((c/rx,s/ry,0)).normalized();return Vector((x,y,z))+n*off
fine=[]
for a,b in zip(ST,ST[1:]):
    k=max(1,int((b[0]-a[0])/.27))
    for i in range(k): fine.append(hullat(a[0]+(b[0]-a[0])*i/k))
fine.append(ST[-1])
loft('hull',[ring(z,rx,ry,0,cy,e,72) for z,rx,ry,cy,e in fine],'hull',(True,False))
rod('probe',(0,-.02,-5.25),(0,-.02,-4.66),.014,'steel',8); lathe('probeb',[(-4.86,.016),(-4.82,.034),(-4.68,.05),(-4.64,.05)],'gold',0,-.02,20)
band('nosering',-3.11,.468,.09,.045); band('nosering2',-2.97,.482,.03,.022)
# rear frame, closed by a dark thermal wall
lathe('rearframe',[(2.50,.90),(2.50,.955),(2.53,.975),(2.66,.975),(2.70,.955),(2.70,.86),(2.62,.84)],'steel',seg=72)
lathe('firewall',[(2.62,.86),(2.64,.42),(2.60,.05)],'foil',seg=48,smooth=60)
for i in range(24):
    a=2*pi*i/24+.06; rod('fb',(.905*cos(a),.905*sin(a),2.68),(.905*cos(a),.905*sin(a),2.722),.017,'steel',6)
# canopy: black glass, small, set back. someone is in there.
C=[]
for i in range(15):
    t=i/14; z=-2.92+2.15*t; h=(sin(pi*t**.62))**.8 if 0<t<1 else 0.02
    base=hullat(z); C.append(ring(z,.05+.285*h,.05+.33*h,0,base[3]+base[2]*.80,2.2,32))
loft('canopy',C,'glass',(True,True),60)
for t,w in ((.30,.03),(.62,.03)):
    i=t*14;k=int(i);z=-2.92+2.15*t;h=(sin(pi*t**.62))**.8;b=hullat(z);R=[]
    for dz,g in((-w,-.03),(-w,.016),(w,.016),(w,-.03)): R.append(ring(z+dz,.05+.285*h+g,.05+.33*h+g,0,b[3]+b[2]*.80,2.2,32))
    loft('cframe',R,'hull',smooth=28)
# spine
S=[]
for z,w,h in((-1.0,.05,.03),(-.8,.12,.10),(-.2,.155,.15),(.8,.165,.17),(1.6,.16,.17),(2.3,.14,.14),(2.55,.12,.08)):
    b=hullat(z);S.append(ring(z,w,h,0,b[3]+b[2]*.985,3.2,28))
loft('spine',S,'hull',(True,True))
# conduits either side of the spine, and along the flanks
for s in(-1,1):
    for da,r in((.33,.022),(.41,.015),(.47,.015)):
        tube('cond',[onhull(z,pi/2-s*da,r*.7) for z in(-.75,-.4,.2,.8,1.4,2.0,2.5)],r,'steel',8,4)
    for z in(-.35,.35,1.05,1.75): 
        p=onhull(z,pi/2-s*.40,.02); box('clamp',p,(.16,.035,.05),'steel',.006,Matrix.Rotation(-s*.32,3,'Z'))
    tube('flank',[onhull(z,(-.62 if s>0 else pi+.62),.02) for z in(-2.3,-1.7,-.9,0,.9,1.7,2.45)],.03,'steel',10,4)
    # louvres breathing heat off the reactor
    for i in range(7):
        z=1.02+i*.145; a=pi/2-s*.86; p=onhull(z,a,.012)
        R=Matrix.Rotation(-s*.78,3,'Z')@Matrix.Rotation(.45,3,'X'); box('louv',p,(.34,.018,.13),'steel',.005,R)
    p=onhull(1.45,pi/2-s*.86,-.012); box('louvb',p,(.42,.05,1.16),'inner',.01,Matrix.Rotation(-s*.78,3,'Z'))
    # thrusters: four small mouths each side of the nose, and at the tail
    for z in(-2.62,2.18):
        a=.12 if s>0 else pi-.12
        if z>0:a=.95 if s>0 else pi-.95
        p=onhull(z,a,.02);out=(onhull(z,a,1)-onhull(z,a,0)).normalized();Rz=Matrix.Rotation(math.atan2(out.y,out.x),3,'Z')
        box('rcs',p,(.09,.17,.24),'hull',.015,Rz)
        for dy,dz in((.045,.06),(-.045,.06),(.045,-.06),(-.045,-.06)):
            q=p+Rz@Vector((.04,dy,dz));q2=q+out*.05+Vector((0,0,dz*.4))
            rod('rcsn',q,q2,.022,'steel',10)
# ---------------- wings: swept, thin, gold on the leading edge
def foil(zl,zt,th,n=13):
    c=zt-zl;U=[]
    for i in range(n):
        t=(1-cos(pi*i/(n-1)))/2; U.append((zl+c*t,th*(2.6*sqrt(t)*(1-t)*.62+.05*(1-t)+.02)))
    return U
WX=[(.55,-1.65,2.62,.150),(.85,-1.05,2.62,.145),(1.05,-.40,2.62,.135),(1.35,.25,2.62,.12),(1.7,.62,2.62,.105),(2.3,.98,2.60,.085),(2.75,1.24,2.56,.062),(2.90,1.42,2.50,.035)]
for s in(-1,1):
    R=[];G=[]
    for x,zl,zt,th in WX:
        U=foil(zl,zt,th);r=[(s*x,y,z) for z,y in U]+[(s*x,-y,z) for z,y in reversed(U)];R.append(r)
        U2=foil(zl-.035,zl+.16,th*.72+.012,9);r=[(s*x,y,z) for z,y in U2]+[(s*x,-y,z) for z,y in reversed(U2)];G.append(r)
    loft('wing',R,'hull',(False,True),32,flip=(s<0)); loft('wedge',G,'gold',(False,True),40,flip=(s<0))
    # flap line, actuators
    for x in(1.32,2.52): box('act',(s*x,-.075,2.3),(.07,.07,.55),'hull',.02)
    rod('tiplight',(s*2.90,0,1.5),(s*2.90,0,2.45),.034,'steel',10)
    for i in range(6): box('rad',(s*1.42,.118-.003*i,1.05+i*.16),(.46,.02,.05),'steel',.006,Matrix.Rotation(-s*.045,3,'Z'))
# ---------------- fin
FY=[(.70,.95,3.02,.085),(.95,1.22,3.04,.080),(1.35,1.62,3.10,.066),(1.72,1.98,3.16,.050)]
def fin(Y,name,mat,grow=0):
    R=[]
    for y,zl,zt,th in Y:
        U=foil(zl,zt,th+grow);R.append([(x,y,z) for z,x in U]+[(-x,y,z) for z,x in reversed(U)])
    return loft(name,R,mat,(True,True),32,flip=True)
fin(FY,'fin','hull'); fin([(1.70,1.96,3.17,.054),(1.80,2.05,3.19,.050),(1.90,2.20,3.17,.036)],'fintip','gold',.006)
# ---------------- the engine: a rocket you can see working
def bellr(t): return .30+.60*(1-(1-t)**2.1)
Z0,Z1=3.36,4.56
out=[(Z0-.34,.40),(Z0-.24,.41),(Z0-.12,.36),(Z0-.04,.315)]+[(Z0+(Z1-Z0)*i/16,bellr(i/16)+.022) for i in range(17)]
lathe('bell',out,'bell',seg=96,smooth=60)
inn=[(Z1,bellr(1)-.012)]+[(Z0+(Z1-Z0)*i/16,bellr(i/16)-.012) for i in range(15,-1,-1)]+[(Z0-.1,.33),(Z0-.3,.36),(Z0-.31,.2),(Z0-.30,.02)]
lathe('bellin',inn,'inner',seg=96,smooth=60,weight=1.4,ends=(False,True),flip=False)
lathe('lip',[(Z1-.10,bellr(.92)+.018),(Z1-.09,.905+.03),(Z1-.03,.905+.058),(Z1+.02,.905+.052),(Z1+.045,.905+.02),(Z1+.04,.885),(Z1-.02,.872)],'gold',seg=96)
for t,h in((.30,.035),(.52,.035),(.73,.038)): band('hat',Z0+(Z1-Z0)*t,bellr(t)+.012,.055,h,seg=96)
lathe('head',[(2.62,.30),(2.70,.40),(2.80,.44),(2.94,.44),(2.99,.47),(3.06,.47),(3.10,.42)],'steel',seg=56)
for i in range(20):
    a=2*pi*i/20; rod('hb',(.445*cos(a),.445*sin(a),2.96),(.445*cos(a),.445*sin(a),3.085),.014,'gold',6)
# turbopumps
for s in(-1,1):
    c=Vector((s*.60,.30,3.02))
    for nm,p in(('tp',[(-.30,.02),(-.29,.10),(-.20,.13),(-.10,.13),(-.07,.18),(.05,.18),(.08,.12),(.24,.12),(.29,.08),(.30,.02)]),):
        lathe(nm,[(c.z+z,r) for z,r in p],'steel',c.x,c.y,28,ends=(True,True))
    band('tpb',c.z-.01,.178,.05,.016,cx=c.x,cy=c.y,seg=28)
    tube('feed',[(s*.60,.30,2.75),(s*.62,.30,2.66),(s*.50,.28,2.62)],.055,'steel',14)
    tube('disch',[(s*.60,.16,3.08),(s*.66,-.02,3.14),(s*.60,-.22,3.22),(s*.42,-.24,3.24)],.048,'steel',14)
    tube('wrap',[(s*.76,.30,3.10),(s*.80,.10,3.35),(s*.78,-.10,3.62),(s*.70,-.22,3.80)],.030,'steel',10)
    tube('fine',[(s*.30,.62,2.72),(s*.36,.56,3.0),(s*.40,.46,3.3),(s*.50,.42,3.62)],.016,'gold',8)
    # gimbal rams: they hold the fire where you point it
    for y in(.62,-.62):
        a=Vector((s*.60,y*.98,2.66));b=Vector((s*.545,y*.90,3.83));m=a.lerp(b,.56)
        rod('ram',a,m,.045,'hull',14);rod('ramp',a.lerp(b,.5),b,.024,'steel',12)
        rod('ramc',a.lerp(b,.52),a.lerp(b,.57),.055,'gold',14)
R=[];# manifold collar round the throat
for k in range(41):
    a=2*pi*k/40;R.append((.46*cos(a),.46*sin(a),3.30))
tube('manifold',R,.05,'steel',12,1,False)
# ---------------- pods
for s in(-1,1):
    x=s*2.0
    lathe('podo',[(.34,.385),(.36,.405),(.42,.425),(.8,.47),(1.4,.50),(2.1,.50),(2.55,.475),(2.72,.455)],'hull',x,0,56)
    lathe('podlip',[(.44,.350),(.36,.352),(.325,.372),(.335,.398),(.40,.428),(.46,.440),(.47,.42)],'gold',x,0,56)
    lathe('podin',[(.42,.355),(.8,.385),(1.1,.39),(1.101,.2)],'inner',x,0,40,flip=True)
    lathe('spike',[(-.18,.004),(.1,.075),(.38,.165),(.62,.225),(.86,.245),(1.1,.24)],'steel',x,0,40)
    band('podb',2.70,.456,.07,.022,'steel',x,0,56)
    n=18  # petals
    for i in range(n):
        a0=2*pi*i/n;d=pi/n*.90;V=[];
        for z,r,k in((2.70,.462,1),(2.95,.455,1),(3.24,.418,.97)):
            for t in(-1,0,1):
                V.append((x+r*cos(a0+t*d*k),r*sin(a0+t*d*k),z))
            for t in(1,0,-1):
                V.append((x+(r-.03)*cos(a0+t*d*k),(r-.03)*sin(a0+t*d*k),z))
        F=[]
        for k in range(2):
            for q in range(6): F.append([k*6+q,k*6+(q+1)%6,(k+1)*6+(q+1)%6,(k+1)*6+q])
        F+=[[17,16,15,14,13,12]]
        mk('petal',V,F,None,'bell',30)
    lathe('podseal',[(2.72,.432),(2.95,.425),(3.20,.388)],'inner',x,0,48)
    lathe('podnz',[(3.268,.394),(3.20,.383),(2.95,.405),(2.6,.40),(2.3,.36)],'inner',x,0,48,weight=1.3)
    lathe('podcone',[(2.3,.37),(2.31,.17),(2.45,.15),(2.75,.07),(2.86,.01)],'inner',x,0,36)
    band('podring',3.235,.402,.06,.038,'gold',x,0,64)
    R=[(x+.25*cos(2*pi*k/28),.25*sin(2*pi*k/28),2.55) for k in range(29)];tube('holder',R,.016,'inner',8,1,False)
    for i in range(6):
        a=2*pi*i/6;rod('hs',(x+.12*cos(a),.12*sin(a),2.5),(x+.39*cos(a),.39*sin(a),2.6),.012,'inner',6)
    for z in(1.0,1.95): band('podstrap',z,.482+(.018 if z>1 else 0),.045,.012,'steel',x,0,56)
    tube('podpipe',[(x-s*.30,.40,1.05),(x-s*.31,.42,1.5),(x-s*.31,.41,2.1),(x-s*.29,.39,2.66)],.02,'steel',8)
    box('podbox',(x,.50,1.45),(.20,.07,.42),'hull',.02); box('podboxb',(x,-.50,1.55),(.26,.07,.55),'hull',.02)
# ---------------- name, stencilled where a mechanic would put it
try:
    fnt=bpy.data.fonts.load('/home/claude/vec/plex.ttf')
except Exception as e: fnt=None;print('font',e)
def stencil(txt,size,M):
    cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=3
    if fnt:cu.font=fnt
    ob=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(ob)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));bpy.data.objects.remove(ob)
    V=[M(v.co) for v in me.vertices];F=[list(p.vertices) for p in me.polygons]
    if (Vector(V[F[0][1]])-Vector(V[F[0][0]])).cross(Vector(V[F[0][2]])-Vector(V[F[0][1]])).x*V[0][0]<0:F=[f[::-1] for f in F]
    o=mk('sten',V,F,None,'stencil',10);bpy.data.meshes.remove(me);return o
for s in(-1,1):
    def fm(c,s=s):
        y=1.20+c.y;z=2.42-s*c.x*1; 
        for a,b in zip(FY,FY[1:]):
            if a[0]<=y<=b[0]:
                t=(y-a[0])/(b[0]-a[0]);zl=a[1]+(b[1]-a[1])*t;zt=a[2]+(b[2]-a[2])*t;th=a[3]+(b[3]-a[3])*t
        q=min(max((z-zl)/(zt-zl),0),1);h=th*(2.6*sqrt(q)*(1-q)*.62+.05*(1-q)+.02)
        return (s*(h+.010),y,z)
    stencil('VECTOR',.24,fm)
    def hm(c,s=s):
        z=-.35-s*c.x;p=onhull(z,(.28+c.y/.95) if s>0 else pi-(.28+c.y/.95),.012);return tuple(p)
    stencil('MOONLINE 01',.15,hm)

# ---------------- finish: apply, shade, unwrap to true scale, join
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
vl=bpy.context.view_layer
for ob in parts:
    if ob.modifiers:
        me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));old=ob.data;ob.modifiers.clear();ob.data=me
    for p in ob.data.polygons:p.use_smooth=True
    ob.data.set_sharp_from_angle(angle=math.radians(ob['sm']))
def area2(me,uv):
    a=0
    for p in me.polygons:
        l=list(p.loop_indices)
        for i in range(1,len(l)-1):
            A,B,C=(uv.data[l[0]].uv,uv.data[l[i]].uv,uv.data[l[i+1]].uv);a+=abs((B-A).cross(C-A))/2
    return a
for ob in parts:
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);vl.objects.active=ob
    uv=ob.data.uv_layers.new(name='atlas');ob.data.uv_layers.active=uv
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False) if ob.name.split('.')[0] in('petal','box','louv','clamp','rcs','act') else None
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=ob.data.uv_layers['atlas'];A=sum(p.area for p in ob.data.polygons);B=area2(ob.data,uv)
    f=sqrt(A/max(B,1e-9))*ob['w']*.05
    for d in uv.data:d.uv=d.uv*f
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
vl.objects.active=parts[0];bpy.ops.object.join();V=vl.objects.active;V.name='VECTOR'
V.data.uv_layers.active=V.data.uv_layers['atlas']
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,margin=.0018,margin_method='FRACTION',shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
me=V.data;uv=me.uv_layers['atlas'];print('uv use',area2(me,uv),'tris',sum(len(p.vertices)-2 for p in me.polygons),'verts',len(me.vertices),[m.name for m in me.materials])
b=np.array([v.co[:] for v in me.vertices]);print(b.min(0),b.max(0))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/vec/vector.blend')
