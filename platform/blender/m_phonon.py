from lib import *
# PHONON: a crystal with the only warmth for light-years inside it, held in a cage. eight arms, built as a lattice, that fold.
# the crystal itself is drawn live (machines.js): you have to be able to see into it.
def tor(name,z,R,r,mat,seg=96,n=14,e=1.0,weight=None,cx=0,cy=0):
    rr=[(z-r*e*cos(2*pi*i/n),R-r*sin(2*pi*i/n)) for i in range(n+1)]
    return lathe(name,rr[::-1],mat,cx,cy,seg,50,weight=weight)
def octo(r,z,g=0): return [((r+g)*cos(pi/8+k*pi/4)/cos(pi/8),(r+g)*sin(pi/8+k*pi/4)/cos(pi/8),z) for k in range(8)]
# --- the hub: an eight sided ring round the crystal's waist. everything hangs from it
def collar(name,z,w,r,h,mat,b=.018):
    P=[(-w/2,0),(-w/2,h-b),(-w/2+b,h),(w/2-b,h),(w/2,h-b),(w/2,0),(-w/2,0)]
    return loft(name,[octo(r,z+dz,g) for dz,g in P],mat,smooth=25)
collar('hub',.10,.34,.80,.085,'hull');collar('hubg',-.095,.05,.80,.10,'gold');collar('hubg',.295,.05,.80,.10,'gold')
collar('pad',.10,.20,.772,.034,'bronze')
for k in range(8):
    a=k*pi/4+pi/8;Rz=Matrix.Rotation(a,3,'Z');p=Vector((.90*cos(a)*1.02,.90*sin(a)*1.02,.10))
    box('corner',p,(.09,.10,.42),'steel',.018,Rz)
    for dz in(-.13,.13):rod('bolt',p+Rz@Vector((.04,0,dz)),p+Rz@Vector((.062,0,dz)),.020,'gold',6)
# front collar and the claws that hold the point
collar('fcol',-.82,.075,.600,.060,'steel');collar('fpad',-.82,.05,.580,.024,'bronze')
for k in range(8):
    a=k*pi/4+pi/8;c,s=cos(a),sin(a)
    rod('cage',(.905*c,.905*s,-.02),(.705*c,.705*s,-.80),.024,'hull',10)
    tube('claw',[(.70*c,.70*s,-.80),(.56*c,.56*s,-1.05),(.395*c,.395*s,-1.27)],.015 if k%2 else .022,'steel',9)
    if k%2==0: box('claw tip',(.375*c,.375*s,-1.285),(.05,.05,.07),'gold',.012,Matrix.Rotation(a,3,'Z'))
    # aft: the cage closes on the drive
    rod('cage',(.905*c,.905*s,.22),(.285*c,.285*s,1.44),.026,'hull',10)
    if k%2==0:tube('feed',[(.84*c,.84*s,.32),(.60*c,.60*s,.98),(.27*c,.27*s,1.40)],.013,'coil',8)
collar('acol',.86,.05,.545,.040,'steel')
for k in range(8):
    a=k*pi/4+pi/8;a2=a+pi/4;rod('brace',(.905*cos(a),.905*sin(a),.24),(.585*cos(a2),.585*sin(a2),.86),.010,'steel',7);rod('brace',(.585*cos(a),.585*sin(a),.86),(.29*cos(a2),.29*sin(a2),1.42),.010,'steel',7)
# --- the passengers: four small flasks, asleep, tucked inside the cage
for k in range(4):
    a=k*pi/2+pi/4+pi/8;c,s=.40*cos(a),.40*sin(a)
    lathe('flask',[(1.02,.01),(1.03,.05),(1.07,.078),(1.27,.078),(1.31,.05),(1.32,.01)],'mli',c,s,22,50,ends=(True,True),weight=.8);band('fb',1.10,.078,.03,.010,'steel',c,s,22);band('fb',1.24,.078,.03,.010,'steel',c,s,22)
# --- the drive: light, let out the back, very little of it
lathe('drv',[(1.38,.20),(1.40,.28),(1.44,.305),(1.66,.305),(1.72,.34),(1.80,.385),(1.83,.385),(1.84,.365)],'hull',0,0,56,30,ends=(True,False));band('drvb',1.50,.303,.035,.022,'gold',seg=56);band('drvb',1.61,.303,.035,.022,'gold',seg=56)
lathe('drvi',[(1.84,.365),(1.80,.350),(1.74,.330),(1.735,.02)],'steel',0,0,56,30,ends=(False,True))
for r in(.10,.17,.24,.31): tor('grid',1.765,r,.0075,'nick',56,8)
for k in range(12):
    a=2*pi*k/12;rod('grid',(.03*cos(a),.03*sin(a),1.765),(.335*cos(a),.335*sin(a),1.765),.0065,'nick',6)
tor('glo',1.752,.275,.012,'lamp',56,8);tor('glo',1.752,.135,.010,'lamp',56,8)
hexbolts(1.83,.375,16,'gold',0,0,.010,0,.012)
# --- one arm. it is drawn eight times (machines.js), hinged where it leaves the hub
part('arm')
X0,X1=1.10,2.58;H=.082
box('knuck',(1.005,0,.10),(.10,.15,.16),'steel',.020);rod('pin',(1.03,-.115,.10),(1.03,.115,.10),.030,'gold',14)
for s in(-1,1): box('fork',(1.085,s*.062,.10),(.13,.030,.12),'hull',.012)
def P(x,k):
    a=pi/2+k*2*pi/3;t=(x-X0)/(X1-X0);h=H*(1-.42*t);return Vector((x,h*cos(a),.10+h*sin(a)))
NB=9
for k in range(3):
    rod('long',P(X0,k),P(X1,k),.0125,'hull',8,weight=.8)
    for i in range(NB):
        x0,x1=X0+(X1-X0)*i/NB,X0+(X1-X0)*(i+1)/NB
        rod('diag',P(x0,k),P(x1,(k+1)%3),.0058,'steel',6);rod('diag',P(x1,k),P(x1,(k+1)%3),.0066,'steel',6)
for i in range(NB+1):
    x=X0+(X1-X0)*i/NB
    for k in range(3): sphere('node',P(x,k),.0185,'nick',10,6)
rod('pipe',(1.06,0,.10),(2.60,0,.10),.0135,'lamp',10,weight=1.0)          # the heat pipe: this is what it loses its warmth through
# leaves, standing off the truss on both sides: they are how it feels the cold
for s in(-1,1):
    for i in range(6):
        x=1.26+i*.222;w=.172*(1-.055*i)
        c=Vector((x,s*(.085+w/2),.10));box('leaf',c,(.190,w,.010),'hull',.004)
        for q in(-.055,0,.055): box('rib',c+Vector((q,0,.009)),(.006,w*.94,.009),'steel',.002)
        rod('stem',(x,0,.10),(x,s*(.085+w*.92),.10),.0062,'coil',6)
        box('edge',c+Vector((0,s*w/2,0)),(.190,.010,.017),'nick',.003)
# the tip: a claw, and a small crystal (drawn live)
lathe('tipr',[(0,.050),(0,.066),(.05,.066),(.05,.050),(0,.050)],'gold',0,0,24,30);t=parts[-1]
for v in t.data.vertices: v.co=Vector((2.585+v.co.z,v.co.x,.10+v.co.y))
for k in range(4):
    a=k*pi/2+pi/4;c,s=cos(a),sin(a);tube('tclaw',[(2.61,.058*c,.10+.058*s),(2.70,.108*c,.10+.108*s),(2.80,.088*c,.10+.088*s)],.0085,'steel',7)
finish('phonon')
