from lib import *
# MEISSNER: a ring colder than the sky, and a magnet floating in it on nothing.
def tor(name,z,R,r,mat,seg=96,n=14,e=1.0,weight=None,cx=0,cy=0,a0=0,a1=None):
    if a1 is None:
        rr=[(z-r*e*cos(2*pi*i/n),R-r*sin(2*pi*i/n)) for i in range(n+1)];return lathe(name,rr[::-1],mat,cx,cy,seg,50,weight=weight)
    RR=[]
    for k in range(seg+1):
        a=a0+(a1-a0)*k/seg;c,s=cos(a),sin(a);RR.append([(cx+(R+r*cos(2*pi*i/n))*c,cy+(R+r*cos(2*pi*i/n))*s,z+r*e*sin(2*pi*i/n)) for i in range(n)])
    return loft(name,RR,mat,(True,True),40,flip=True,weight=weight)
RR_=1.90
# --- the winding, all the way round, and the jacket over most of it
tor('wind',0,RR_,.232,'coil',168,20,weight=1.1)
for k in range(12):
    a=2*pi*k/12+pi/12;g=.155
    tor('jack',0,RR_,.288,'rime',14,22,a0=a-pi/12+g*.62,a1=a+pi/12-g*.62,weight=1.15)
    for d in(-1,1):
        q=a+d*(pi/12-g*.62);tor('lipr',0,RR_,.306,'steel',3,22,a0=q-.012,a1=q+.012)
        for j in range(8):
            t=2*pi*j/8+.2;r=RR_+.283*cos(t);p=Vector((r*cos(q),r*sin(q),.283*sin(t)));tn=Vector((-sin(q),cos(q),0));rod('bolt',p-tn*.024,p+tn*.024,.015,'gold',6)
    # across each window, two straps
    w=a-pi/12
    for d in(-1,1):
        q=w+d*.030;tor('strap',0,RR_,.250,'steel',2,18,a0=q-.007,a1=q+.007)
    Rz=Matrix.Rotation(a,3,'Z')
    box('foot',Rz@Vector((RR_+.30,0,0)),(.10,.17,.26),'hull',.022,Rz)
    if k%3==1: 
        lathe('turret',[(.0,.0)]*2,'steel') if 0 else rod('turret',Rz@Vector((RR_+.30,0,0)),Rz@Vector((RR_+.50,0,0)),.055,'steel',18);rod('turrc',Rz@Vector((RR_+.49,0,0)),Rz@Vector((RR_+.53,0,0)),.075,'gold',18)
tor('main',-.10,RR_+.372,.022,'steel',144,8);tor('main',.10,RR_+.372,.022,'steel',144,8)
for k in range(12):
    a=2*pi*k/12+pi/12+.16
    for z in(-.10,.10): rod('tee',((RR_+.372)*cos(a),(RR_+.372)*sin(a),z),((RR_+.27)*cos(a),(RR_+.27)*sin(a),z*.6),.013,'steel',7)
tor('lit',0,RR_-.302,.012,'lamp',144,8)
# --- the keel: power, leads, and what pushes it
Y=-1.90
box('pyl',(0,Y-.31,.22),(.34,.30,.62),'hull',.045);box('pyl2',(0,Y-.31,.56),(.27,.23,.10),'steel',.02)
def K(z,k):
    a=pi/2+k*2*pi/3;h=.150;return Vector((h*cos(a),Y-.16+h*sin(a)*1.0,z))
for k in range(3): rod('kl',K(.46,k),K(2.16,k),.026,'hull',10)
for i in range(7):
    z0=.50+i*.235;z1=z0+.235
    for k in range(3): rod('kd',K(z0,k),K(z1,(k+1)%3),.010,'steel',6);rod('kd',K(z1,k),K(z1,(k+1)%3),.011,'steel',6)
for s in(-1,1):          # current leads: the only way heat gets in
    tube('lead',[(s*.16,Y+.05,.24),(s*.24,Y-.02,.70),(s*.215,Y-.10,1.40),(s*.24,Y-.02,2.12)],.030,'coil',12,weight=1.0)
    for z in(.70,1.05,1.40,1.75): box('lc',(s*.215,Y-.075,z),(.09,.09,.05),'gold',.012)
    lathe('dew',[(.72,.01),(.73,.06),(.77,.115),(.84,.140),(1.40,.140),(1.47,.115),(1.51,.06),(1.52,.01)],'nick',s*.27,Y-.36,34,50,ends=(True,True));band('dwb',.92,.140,.035,.013,'steel',s*.27,Y-.36,34);band('dwb',1.30,.140,.035,.013,'steel',s*.27,Y-.36,34)
    tube('dl',[(s*.27,Y-.36,.72),(s*.24,Y-.34,.60),(s*.14,Y-.31,.54)],.016,'steel',8)
    box('win',(s*.173,Y-.30,.20),(.008,.09,.30),'lamp',.003)
box('bus',(0,Y-.36,1.12),(.17,.16,.50),'hull',.03)
# aft coil: a nozzle with no walls
tor('ncoil',2.42,.42,.066,'coil',84,14,cy=Y);
for k in range(8):
    a=2*pi*k/8+pi/8;tor('njack',2.42,.42,.088,'rime',6,14,cy=Y,a0=a-.27,a1=a+.27);Rz=Matrix.Rotation(a+pi/8,3,'Z');box('nc',Vector((0,Y,2.42))+Rz@Vector((.42,0,0)),(.215,.045,.215),'steel',.014,Rz)
for k in range(3):
    p=K(2.16,k);a=pi/2+k*2*pi/3;rod('ns',p,(.40*cos(a),Y+.40*sin(a),2.34),.022,'hull',10)
lathe('src',[(2.02,.02),(2.03,.09),(2.10,.115),(2.20,.115),(2.24,.095),(2.25,.03)],'hull',0,Y,36,30,ends=(True,True));tor('srcg',2.252,.055,.012,'lamp',32,8,cy=Y);tor('nlit',2.36,.338,.010,'lamp',72,8,cy=Y)
for s in(-1,1):
    stencil('MEISSNER',.10,lambda c,s=s:(s*.1745,Y-.40+c.y,.22-s*c.x))
# --- the magnet. nothing holds it
part('puck')
lathe('pf',[(-.135,.06),(-.150,.10),(-.150,.42),(-.142,.45),(-.128,.56),(-.105,.60)],'nick',0,0,96,30,flip=True)
lathe('pfc',[(-.135,.06),(-.172,.055),(-.180,.03),(-.180,.002)],'gold',0,0,40,30)
lathe('prim',[(-.105,.60),(-.095,.628),(-.030,.640),(.030,.640),(.095,.628),(.105,.60)],'steel',0,0,96,30)
band('pb',-.0,.638,.045,.018,'gold',seg=96)
for r in(.20,.31): tor('pg',-.150,r,.009,'gold',72,8)
for k in range(18):
    a=2*pi*k/18;box('ps',(.505*cos(a),.505*sin(a),-.142),(.085,.030,.020),'steel',.005,Matrix.Rotation(a,3,'Z'))
# its other face: a hatch, and the ones asleep inside
lathe('pk',[(.105,.60),(.120,.57),(.128,.42),(.150,.38),(.156,.24),(.150,.225)],'hull',0,0,96,30);lathe('pw',[(.150,.225),(.142,.20),(.146,.10),(.150,.003)],'glass',0,0,56,40);tor('pwl',.156,.236,.010,'lamp',64,8)
hexbolts(.124,.48,16,'gold',0,0,.015,0,.022)
for k in range(3):
    a=2*pi*k/3+.5;box('grip',(.31*cos(a),.31*sin(a),.170),(.035,.13,.030),'gold',.010,Matrix.Rotation(a,3,'Z'))
box('notch',(.60,0,.0),(.10,.09,.23),'gold',.014)
finish('meissner')
