from lib import *
# MISER: a flask. foil on foil, hung in a frame by threads, so that what it has stays in.
def tor(name,z,R,r,mat,seg=96,n=14,e=1.0,weight=None,cx=0,cy=0):
    rr=[(z-r*e*cos(2*pi*i/n),R-r*sin(2*pi*i/n)) for i in range(n+1)]
    return lathe(name,rr[::-1],mat,cx,cy,seg,50,weight=weight)
# --- the flask, dressed
F=[(-1.93,.30),(-1.90,.42),(-1.80,.60),(-1.62,.78),(-1.38,.92),(-1.10,.99),(-.70,1.0),(-.2,1.0),(.3,1.0),(.8,1.0),(1.10,.985),(1.33,.90),(1.50,.76),(1.60,.60),(1.63,.44)]
def prof(z):
    z=min(max(z,F[0][0]),F[-1][0])
    for (a,ra),(b,rb) in zip(F,F[1:]):
        if a-1e-6<=z<=b+1e-6:return ra+(rb-ra)*(z-a)/(b-a)
Zs=[-1.93+3.56*i/70 for i in range(71)]
def pil(z,a):      # it bulges between the straps
    return .018*abs(sin(pi*(z+1.9)/.50))**.6*abs(sin(4*a+.4))**.5+.010*sin(z*7+a*3)*sin(a*5-z*4)
R=[]
for z in Zs:
    r=prof(z);R.append([((r+pil(z,2*pi*i/96))*cos(2*pi*i/96),(r+pil(z,2*pi*i/96))*sin(2*pi*i/96),z) for i in range(96)])
loft('flask',R,'mli',(True,True),60)
for z in(-1.02,0,1.02):
    band('hoop',z,1.012,.085,.022,'steel',seg=96);band('hoop2',z,1.026,.030,.016,'gold',seg=96)
    for k in range(8):
        a=k*pi/4+pi/8;Rz=Matrix.Rotation(a,3,'Z');box('lug',Rz@Vector((1.052,0,z)),(.05,.10,.12),'steel',.012,Rz)
# --- the frame: it carries the load and touches the flask only by threads
RC=1.36
for z in(-1.30,1.30):
    tor('frame',z,RC,.046,'hull',96,12);tor('frame2',z,RC+.0,.052,'hull',8,10) if 0 else None
    for k in range(16):
        a=k*pi/8;Rz=Matrix.Rotation(a,3,'Z');box('fc',Rz@Vector((RC,0,z)),(.125,.055 if k%2 else .10,.125),'steel',.014,Rz)
for k in range(8):
    a=k*pi/4;c,s=cos(a),sin(a);rod('longe',(RC*c,RC*s,-1.30),(RC*c,RC*s,1.30),.028,'hull',12)
    a2=a+pi/4
    rod('xb',(RC*c,RC*s,-1.30),(RC*cos(a2),RC*sin(a2),0),.008,'steel',6);rod('xb',(RC*c,RC*s,0),(RC*cos(a2),RC*sin(a2),1.30),.008,'steel',6);rod('xb',(RC*cos(a2),RC*sin(a2),0),(RC*c,RC*s,1.30),.008,'steel',6);rod('xb',(RC*cos(a2),RC*sin(a2),-1.30),(RC*c,RC*s,0),.008,'steel',6)
    box('mid',(RC*c,RC*s,0),(.09,.09,.12),'steel',.014,Matrix.Rotation(a,3,'Z'))
    for zf,zh in((-1.30,-1.02),(1.30,1.02)):                      # the threads: glass fibre, thin as they dare
        for d in(-1,1):
            b=a+d*pi/8;rod('thread',(RC*.975*c,RC*.975*s,zf),(1.075*cos(b),1.075*sin(b),zh),.0105,'bone',7,weight=.5)
# --- the neck, and the pilot light behind the glass
lathe('neck',[(-1.90,.30),(-1.98,.335),(-2.03,.335),(-2.04,.27),(-2.20,.25),(-2.21,.335),(-2.27,.345),(-2.30,.33),(-2.30,.235),(-2.245,.215)],'steel',0,0,56,28,flip=True)
hexbolts(-2.325,.285,12,'gold',0,0,.016);lathe('port',[(-2.262,.004),(-2.262,.12),(-2.250,.222)],'glass',0,0,40,50,flip=True);tor('pilot',-2.292,.226,.011,'lamp',56,8)
for k in range(6):
    a=k*pi/3+.3;tube('vent',[(.27*cos(a),.27*sin(a),-2.10),(.50*cos(a),.50*sin(a),-2.06),(.66*cos(a),.66*sin(a),-1.86)],.015,'steel',8)
# --- filler stack, on top, with a hand wheel
rod('stack',(0,.94,-.50),(0,1.34,-.50),.050,'steel',18);lathe('gland',[(0,.075),(0,.10),(.04,.10),(.04,.075),(0,.075)],'gold',0,0,24,30);g=parts[-1]
for v in g.data.vertices: v.co=Vector((v.co.x,1.16+v.co.z,-.50+v.co.y))
tube('fill',[(0,1.27,-.50),(.16,1.30,-.36),(.18,1.24,.10),(.16,1.12,.40),(.12,1.0,.56)],.026,'steel',10)
# --- small bottles under the frame: what it saves of what it spends
for s in(-1,1):
    for z in(-.62,.42):
        c=(s*.86,-1.06);lathe('bot',[(z-.34,.01),(z-.33,.06),(z-.28,.115),(z-.20,.145),(z+.20,.145),(z+.28,.115),(z+.33,.06),(z+.34,.01)],'bone' if z<0 else 'mli',c[0],c[1],30,50,ends=(True,True),weight=.8)
        band('bb',z-.14,.145,.03,.012,'steel',c[0],c[1],30);band('bb',z+.14,.145,.03,.012,'steel',c[0],c[1],30);rod('bv',(c[0],c[1],z+.33),(c[0],c[1],z+.42),.018,'steel',8)
    tube('bp',[(s*.86,-1.06,-.21),(s*.80,-1.16,-.10),(s*.86,-1.06,.06)],.012,'steel',7)
# --- aft: hot neck, engine, and the cold side
lathe('hneck',[(1.62,.46),(1.70,.46),(1.70,.30),(1.90,.26),(1.96,.30),(2.12,.30),(2.16,.24),(2.30,.20)],'steel',0,0,56,28)
for k in range(12):
    a=2*pi*k/12;Rz=Matrix.Rotation(a,3,'Z');ti=Rz@Matrix.Rotation(-.16,3,'Y')
    c=Rz@Vector((1.10,0,1.80))
    def leaf(z0,z1,g=0):      # wider as it goes out, with a rounded end
        o=[(-.46,.10),(-.30,.115),(.10,.172),(.34,.200),(.43,.185),(.475,.13)];return [(x,w-g) for x,w in o]+[(x,-w+g) for x,w in o[::-1]]
    LV=[c+ti@Vector((x,y,zz)) for zz,g in((-.010,0),(.010,0)) for x,y in leaf(0,0,g)];n_=12
    ob=mk('box',LV,[list(range(n_))[::-1],[n_+i for i in range(n_)]]+[[i,(i+1)%n_,n_+(i+1)%n_,n_+i] for i in range(n_)],None,'hull',30)
    for q in range(9): 
        x=-.40+q*.098;w=.105+(x+.46)*.108;box('fin',c+ti@Vector((x,0,.021)),(.010,w*1.84,.024),'steel',.003,ti)
    for sg in(-1,1): rod('prim',c+ti@Vector((-.44,sg*.103,.004)),c+ti@Vector((.36,sg*.198,.004)),.011,'nick',7)
    rod('pspine',c+ti@Vector((-.46,0,-.02)),c+ti@Vector((.44,0,-.02)),.016,'steel',8)
    tube('capil',[Rz@Vector((.30,0,1.93)),Rz@Vector((.52,0,1.80)),Rz@Vector((.90,0,1.805))],.013,'coil',7)
tor('pring',1.725,.74,.022,'steel',72,10)
for k in range(2):                                                       # two cylinders, in a vee
    for s in(-1,1):
        d=Vector((s*.62,.78 if k==0 else -.78,0)).normalized();b=Vector((0,0,2.04))
        rod('cyl',b+d*.24,b+d*.56,.082,'steel',22)
        for q in range(6): rod('cfin',b+d*(.33+q*.036),b+d*(.343+q*.036),.106,'hull',22)
        rod('head',b+d*.56,b+d*.60,.094,'gold',22);tube('port',[b+d*.585,b+d*.62+Vector((0,0,.12)),b+d*.42+Vector((0,0,.22)),b+d*.24+Vector((0,0,.20))],.018,'steel',8)
Z0,Z1=2.30,2.95
def br(t):return .13+.27*(1-(1-t)**2.1)
lathe('bell',[(2.20,.20),(2.26,.165)]+[(Z0+(Z1-Z0)*i/14,br(i/14)+.012) for i in range(15)],'bell',0,0,72,60)
lathe('bellin',[(Z1,br(1)-.007)]+[(Z0+(Z1-Z0)*i/14,br(i/14)-.007) for i in range(13,-1,-1)]+[(2.24,.14),(2.23,.01)],'inner',0,0,72,60,ends=(False,True),weight=1.4)
lathe('lip',[(Z1-.04,br(.94)+.01),(Z1-.03,.415),(Z1,.430),(Z1+.022,.418),(Z1+.018,.394),(Z1-.01,.388)],'gold',0,0,72)
for t in(.4,.72): band('hat',Z0+(Z1-Z0)*t,br(t)+.007,.03,.017,'gold',0,0,72)
for s in(-1,1):
    stencil('MISER',.17,lambda c,s=s:(s*.862+s*.1475,-1.06+c.y*.62,-.62-s*c.x*.62))
# --- the hand wheel turns
part('valve')
tor('hw',0,.19,.018,'bronze',48,10)
hw=[parts[-1]]
spokes('hws',0,.016,.02,.185,5,.020,'bronze');hw+=parts[-5:]
rod('hwh',(0,0,-.03),(0,0,.04),.035,'gold',14);hw.append(parts[-1])
for o in hw:
    for v in o.data.vertices: v.co=Vector((v.co.x,1.37+v.co.z,-.50-v.co.y))
# --- the flywheel: it goes round when it is spending, and when it is not, it hardly does
part('wheel')
cog('fly',2.10,.075,.60,.70,40,.028,'bronze',b=.014);spokes('flys',2.10,.045,.30,.62,6,.055,'bronze',ph=.26);band('flyh',2.10,.285,.10,.035,'gold',seg=48)
for k in range(6):
    a=k*pi/3+.26;rod('wt',(.60*cos(a+.52),.60*sin(a+.52),2.045),(.60*cos(a+.52),.60*sin(a+.52),2.155),.036,'nick',14)
finish('miser')
