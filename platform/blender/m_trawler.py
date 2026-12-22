from lib import *
# TRAWLER: a working boat. it opens its mouth and the sky goes in.
Y=.1
# --- spine: keel girder with a pressure hull slung on it
H=[(-1.30,.20,.20),(-1.18,.30,.30),(-.95,.36,.36),(-.2,.40,.40),(.9,.42,.42),(1.7,.42,.42),(2.05,.38,.38),(2.12,.34,.34)]
loft('press',[ring(z,rx,ry,0,Y,2.8,64) for z,rx,ry in H],'hull',(True,True),30)
for z in(-.75,-.05,.65,1.35,1.9): 
    q=.375 if z<-.5 else .403 if z<0 else .41 if z<1 else .42 if z<1.8 else .395;R=[ring(z+dz,q+g,q+g,0,Y,2.8,64) for dz,g in((-.04,-.06),(-.04,.02),(-.025,.032),(.025,.032),(.04,.02),(.04,-.06))];loft('rib',R,'steel',smooth=28)
box('house',(0,Y+.53,.35),(.42,.34,.78),'hull',.05); box('houset',(0,Y+.72,.38),(.32,.06,.56),'hull',.02)
for s in(-1,1): box('win',(s*.215,Y+.56,.30),(.015,.11,.46),'glass',.004)
box('winf',(0,Y+.57,-.045),(.30,.12,.015),'glass',.004); box('wina',(0,Y+.57,.745),(.26,.10,.015),'lamp',.004)
rod('mast',(0,Y+.75,.45),(0,Y+1.45,.50),.018,'steel',10);rod('mast2',(-.22,Y+1.22,.49),(.22,Y+1.22,.49),.010,'steel',8);sphere('mastl',(0,Y+1.47,.50),.032,'lamp',14,8)
lathe('dish',[(.60,.02),(.62,.10),(.68,.16),(.67,.165),(.60,.115),(.585,.02)],'bone',.0,Y+1.02,28,flip=True)
# --- hydrogen, in four tanks strapped down
for s in(-1,1):
    for y,z0,L in((.36,.62,1.25),(-.34,-.35,2.05)):
        c=(s*.62,Y+y);r=.225
        lathe('tank',[(z0-.16,.01),(z0-.14,.09),(z0-.09,.16),(z0,.215),(z0+.06,r),(z0+L-.06,r),(z0+L,.215),(z0+L+.09,.16),(z0+L+.14,.09),(z0+L+.16,.01)],'foil' if y>0 else 'bone',c[0],c[1],40,50,ends=(True,True))
        for f in(.18,.5,.82): band('strap',z0+L*f,r,.05,.014,'steel',c[0],c[1],40)
        rod('valve',(c[0],c[1],z0+L+.14),(c[0],c[1],z0+L+.26),.035,'steel',12);tube('vpipe',[(c[0],c[1],z0+L+.22),(c[0]*.8,Y+y*.8,z0+L+.32),(s*.30,Y+y*.4,z0+L+.36)],.026,'steel',10)
        for f in(.3,.7): box('sad',(s*.46,Y+y*.86,z0+L*f),(.18,.10,.12),'hull',.02)
# --- mouth structure: fixed bearing ring and six struts
def tor(name,z,R,r,mat,seg=96,n=14,e=1.0,weight=None):
    rr=[(z-r*e*cos(2*pi*i/n),R-r*sin(2*pi*i/n)) for i in range(n+1)]
    return lathe(name,rr[::-1],mat,0,Y,seg,50,weight=weight)
tor('ring2',-1.50,1.50,.085,'steel'); 
for i in range(18):
    a=2*pi*i/18;box('r2c',(1.50*cos(a),Y+1.50*sin(a),-1.50),(.22,.13,.21),'hull',.02,Matrix.Rotation(a,3,'Z'))
tor('bearing',-2.02,1.93,.05,'steel')
for i in range(6):
    a=2*pi*i/6+pi/6;c,s=cos(a),sin(a)
    rod('strut',(.33*c,Y+.33*s,-.75),(1.44*c,Y+1.44*s,-1.44),.050,'hull',14);rod('strut2',(1.50*c,Y+1.50*s,-1.52),(1.92*c,Y+1.92*s,-2.0),.040,'hull',12)
    rod('ram',(.36*c,Y+.36*s,-.10),(.95*c,Y+.95*s,-1.09),.026,'steel',10);rod('ramb',(.36*c,Y+.36*s,-.10),(.62*c,Y+.62*s,-.54),.042,'hull',12)
    tube('feed',[(1.47*cos(a+.12),Y+1.47*sin(a+.12),-1.44),(.95*cos(a+.10),Y+.95*sin(a+.10),-1.02),(.40*cos(a+.05),Y+.40*sin(a+.05),-.62)],.016,'steel',8)
# throat: compression stages, glass between them
for k,z in enumerate((-1.62,-1.42,-1.24)): tor('stage',z,.46-.07*k,.05,'steel',56,12)
lathe('gullet',[(-1.66,.44),(-1.30,.27),(-1.15,.20)],'inner',0,Y,48,flip=True); 
lathe('gulleto',[(-1.66,.46),(-1.30,.29),(-1.18,.24)],'hull',0,Y,48)
for i in range(8):
    a=2*pi*i/8; rod('sbar',(.46*cos(a),Y+.46*sin(a),-1.62),(.32*cos(a),Y+.32*sin(a),-1.16),.017,'steel',8)
# --- radiators: the vanes of the live one, now doing a job
for s in(-1,1):
    Rz=Matrix.Rotation(s*.15,3,'Z')
    c=Vector((s*1.42,Y+.05,1.62))
    box('vane',c,(1.05,.045,1.42),'hull',.012,Rz)
    for k in range(11): box('fin',c+Rz@Vector((0,.035,-.62+k*.124)),(.96,.045,.020),'steel',.004,Rz)
    for sg in(-1,1): box('vfr',c+Rz@Vector((sg*.53,0,0)),(.06,.085,1.50),'steel',.015,Rz)
    box('vlit',c+Rz@Vector((s*.565,.0,0)),(.014,.03,1.2),'lamp',.003,Rz)
    for z in(1.15,2.05): rod('varm',(s*.38,Y-.02,z),(s*.92,Y+.0,z),.045,'hull',12)
    tube('vcool',[(s*.40,Y+.12,1.5),(s*.70,Y+.20,1.35),(s*.92,Y+.08,1.10)],.022,'steel',9)
    # net booms, folded along the flanks
    rod('boomo',(s*.50,Y-.62,1.9),(s*1.30,Y-.80,-1.30),.035,'gold',12);rod('boomt',(s*1.30,Y-.80,-1.30),(s*1.42,Y-.83,-1.72),.022,'steel',10)
    lathe('winch',[(1.86,.02),(1.86,.13),(1.89,.13),(1.90,.08),(2.06,.08),(2.07,.13),(2.10,.13),(2.10,.02)],'gold',s*.50,Y-.62,28,ends=(True,True))
    for k in range(6):
        z=-.9+k*.52;f=(1.9-z)/3.2;rod('net',(s*(.50+.80*f),Y-.62-.18*f,z),(s*.40,Y-.30,z+.18),.007,'steel',5)
# --- engine: small, honest
lathe('ehead',[(2.10,.30),(2.16,.34),(2.34,.34),(2.40,.30),(2.52,.22)],'steel',0,Y,48)
hexbolts(2.33,.315,16,'gold',0,Y,.013)
Z0,Z1=2.62,3.32
def br(t):return .15+.31*(1-(1-t)**2.1)
lathe('bell',[(2.44,.21),(2.54,.19)]+[(Z0+(Z1-Z0)*i/14,br(i/14)+.014) for i in range(15)],'bell',0,Y,80,60)
lathe('bellin',[(Z1,br(1)-.008)]+[(Z0+(Z1-Z0)*i/14,br(i/14)-.008) for i in range(13,-1,-1)]+[(2.52,.17),(2.51,.01)],'inner',0,Y,80,60,ends=(False,True),weight=1.4)
lathe('lip',[(Z1-.05,br(.93)+.01),(Z1-.04,.475),(Z1,.492),(Z1+.025,.478),(Z1+.02,.45),(Z1-.01,.443)],'gold',0,Y,80)
for t in(.38,.68): band('hat',Z0+(Z1-Z0)*t,br(t)+.008,.035,.020,'gold',0,Y,80)
for i in range(4):
    a=2*pi*i/4+pi/4;rod('gim',(.40*cos(a),Y+.40*sin(a),2.08),(.36*cos(a),Y+.36*sin(a),2.86),.022,'steel',10);tube('fp',[(.30*cos(a+.4),Y+.30*sin(a+.4),2.14),(.37*cos(a+.4),Y+.37*sin(a+.4),2.40),(.27*cos(a+.4),Y+.27*sin(a+.4),2.70)],.022,'steel',9)
for s in(-1,1):
    def nm(c,s=s):
        return (s*.422,Y-.02+c.y,-.45-s*c.x)
    stencil('TRAWLER',.15,nm)
# --- the mouth, which turns
part('mouth')
tor('coil',-2.20,2.10,.14,'hull',120,18,weight=1.2)
for i in range(24):
    a=2*pi*i/24;Rz=Matrix.Rotation(a,3,'Z');c=Vector((2.10*cos(a),Y+2.10*sin(a),-2.20))
    box('clamp',c,(.33,.12,.33),'steel',.022,Rz)
    if i%2==0:
        box('mag',c+Rz@Vector((-.02,.275,0)),(.31,.20,.30),'gold',.03,Rz)
    p=lambda da,r,z:(r*cos(a+da),Y+r*sin(a+da),z)
    rod('blade',p(.06,1.96,-2.22),p(.20,1.74,-2.12),.020,'steel',8)
tor('mlit',-2.355,2.10,.022,'lamp',120,8);tor('mlit2',-2.09,1.985,.016,'lamp',120,8);tor('hose',-2.09,2.225,.022,'steel',120,8)
# --- its field ring, turning against it
part('counter')
tor('cr',-1.85,1.80,.035,'gold',110,10)
for i in range(16):
    a=2*pi*i/16;Rz=Matrix.Rotation(a,3,'Z');c=Vector((1.80*cos(a),Y+1.80*sin(a),-1.85));box('em',c,(.13,.10,.12),'steel',.015,Rz);box('eml',c+Rz@Vector((-.075,0,0)),(.03,.06,.07),'lamp',.006,Rz)
finish('trawler')
