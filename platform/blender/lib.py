# VECTOR, modelled in Blender, in the game's own axes: -z is forward, +y is up.
import bpy, math, numpy as np, random
from math import pi, sin, cos, sqrt
from mathutils import Vector, Matrix
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS=['hull','gold','steel','bell','inner','glass','foil','stencil','bone','bronze','lamp','mli','rime','coil','nick']
for m in MATS: bpy.data.materials.new(m)
WEIGHT=dict(mli=1.15,rime=1.0,coil=1.0,nick=1.1,bone=1.0,bronze=1.1,lamp=.5,hull=1.0,gold=1.1,steel=1.25,bell=1.5,inner=1.1,glass=.6,foil=.8,stencil=1.2)
parts=[]
PART=[0]
PARTS=['body']
def part(n):
    if n not in PARTS:PARTS.append(n)
    PART[0]=PARTS.index(n)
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
    me.materials.append(bpy.data.materials[mat]); ob['w']=weight or WEIGHT[mat]; ob['sm']=smooth; ob['part']=PART[0]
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
    return lathe(name,[(z-w/2,r-h*.3),(z-w/2,r+h-b),(z-w/2+b,r+h),(z+w/2-b,r+h),(z+w/2,r+h-b),(z+w/2,r-h*.3),(z-w/2,r-h*.3)],mat,cx,cy,seg,28)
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
    return loft(name,R,mat,(True,True),40,flip=False,weight=weight or WEIGHT[mat]*(.22 if r<.010 else .5 if r<.028 else .85))
def rod(name,a,b,r,mat='steel',seg=12,**k): return tube(name,[a,b],r,mat,seg,1,False,**k)


fnt=bpy.data.fonts.load('/home/claude/vec/plex.ttf')
def stencil(txt,size,M):
    cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=3
    if fnt:cu.font=fnt
    ob=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(ob)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));bpy.data.objects.remove(ob)
    V=[M(v.co) for v in me.vertices];F=[list(p.vertices) for p in me.polygons]
    if (Vector(V[F[0][1]])-Vector(V[F[0][0]])).cross(Vector(V[F[0][2]])-Vector(V[F[0][1]])).x*V[0][0]<0:F=[f[::-1] for f in F]
    o=mk('sten',V,F,None,'stencil',10);bpy.data.meshes.remove(me);return o

def sphere(name,c,r,mat,seg=36,n=18,sq=1.0,**k):
    return lathe(name,[(c[2]-r*sq*cos(pi*i/n),max(.004,r*sin(pi*i/n))) for i in range(n+1)],mat,c[0],c[1],seg,60,**k)
def cog(name,z,w,ri,ro,teeth,depth,mat,cx=0,cy=0,club=.0,b=.012,seg=8):
    """a cut wheel: rim with teeth, chamfered"""
    N=teeth*seg
    def out(g):
        o=[]
        for i in range(N):
            f=(i%seg)/seg; h=1.0 if .30<=f<.62 else (.5 if .18<=f<.30 or .62<=f<.75 else 0)
            a=2*pi*(i/N)+(club*h/teeth); r=ro+depth*h-g; o.append((cx+r*cos(a),cy+r*sin(a)))
        return o
    def inn(g): return [(cx+(ri+g)*cos(2*pi*i/N),cy+(ri+g)*sin(2*pi*i/N)) for i in range(N)]
    R=[[(x,y,zz) for x,y in q] for q,zz in((inn(b),z-w/2),(out(b),z-w/2),(out(0),z-w/2+b),(out(0),z+w/2-b),(out(b),z+w/2),(inn(b),z+w/2),(inn(0),z+w/2-b),(inn(0),z-w/2+b),(inn(b),z-w/2))]
    return loft(name,R,mat,smooth=30)
def spokes(name,z,w,r0,r1,n,t,mat,cx=0,cy=0,ph=0,tw=0):
    for i in range(n):
        a=2*pi*i/n+ph; m=(r0+r1)/2; box(name,(cx+m*cos(a),cy+m*sin(a),z),(r1-r0+.03,t,w),mat,.012,Matrix.Rotation(a,3,'Z'))
def hexbolts(z,r,n,mat='bronze',cx=0,cy=0,s=.025,ph=0,h=.03):
    for i in range(n):
        a=2*pi*i/n+ph; rod('bolt',(cx+r*cos(a),cy+r*sin(a),z),(cx+r*cos(a),cy+r*sin(a),z+h),s,mat,6)
def finish(out):
    import json
    globals()['OUT']=out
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
        bpy.ops.mesh.normals_make_consistent(inside=False) if ob.name.split('.')[0] in('petal','box','louv','clamp','rcs','act','spoke') else None
        bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004)
        bpy.ops.object.mode_set(mode='OBJECT')
        uv=ob.data.uv_layers['atlas'];A=sum(p.area for p in ob.data.polygons);B=area2(ob.data,uv)
        f=sqrt(A/max(B,1e-9))*ob['w']*.05
        for d in uv.data:d.uv=d.uv*f
    for ob in parts:
        at=ob.data.attributes.new('part','INT','FACE')
        for d in at.data:d.value=ob['part']
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    vl.objects.active=parts[0];bpy.ops.object.join();V=vl.objects.active;V.name='VECTOR'
    V.data.uv_layers.active=V.data.uv_layers['atlas']
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin=.0015,margin_method='FRACTION',shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    me=V.data;uv=me.uv_layers['atlas'];print('uv use',area2(me,uv),'tris',sum(len(p.vertices)-2 for p in me.polygons),'verts',len(me.vertices),[m.name for m in me.materials])
    b=np.array([v.co[:] for v in me.vertices]);print(b.min(0),b.max(0))
    V['parts']=','.join(PARTS)
    bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/vec/{out}.blend')

