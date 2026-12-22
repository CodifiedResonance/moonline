from lib import *
# CARAVEL: a boat built by people who only had light to work with
ST=[(-3.75,.012,.02,.34,2),(-3.55,.045,.07,.315,2.1),(-3.2,.105,.13,.275,2.2),(-2.7,.17,.175,.235,2.4),(-2.0,.235,.21,.205,2.7),(-1.1,.285,.235,.19,3),(0,.305,.25,.185,3.1),(1.0,.30,.25,.19,3.1),(1.8,.275,.24,.205,3),(2.35,.24,.215,.225,2.8),(2.62,.215,.19,.24,2.6)]
def at(z):
    for a,b in zip(ST,ST[1:]):
        if a[0]<=z<=b[0]:
            t=(z-a[0])/(b[0]-a[0]);return [a[i]+(b[i]-a[i])*t for i in range(5)]
    return ST[-1]
F=[]
for a,b in zip(ST,ST[1:]):
    k=max(1,int((b[0]-a[0])/.16))
    F+=[at(a[0]+(b[0]-a[0])*i/k) for i in range(k)]
F.append(ST[-1])
def strake(z,rx,ry,cy,e):   # lapped planks: each one steps over the next
    o=[];n=80
    for i in range(n):
        a=2*pi*i/n;c,s=cos(a),sin(a);k=((i*10/n)%1.0);g=1+.045*(1-k)*min(1,rx/.12)
        o.append((g*rx*math.copysign(abs(c)**(2/e),c),cy+g*ry*math.copysign(abs(s)**(2/e),s),z))
    return o
loft('hull',[strake(*f) for f in F],'hull',(True,True),24)
lathe('transom',[(2.60,.20),(2.64,.215),(2.68,.20),(2.685,.02)],'gold',0,.24,48,ends=(True,True)); 
rod('sprit',(0,.33,-3.6),(0,.47,-4.35),.022,'gold',12); sphere('spritb',(0,.475,-4.37),.04,'gold',18,10)
for z in(-2.72,-1.15,.95,2.2):
    f=at(z);R=[]
    for dz,g in((-.035,-.01),(-.035,.018),(-.02,.028),(.02,.028),(.035,.018),(.035,-.01)): R.append(ring(z+dz,f[1]*1.045+g,f[2]*1.045+g,0,f[3],f[4],64))
    loft('frame',R,'gold',smooth=28)
# deck: hatches, a glass blister, lines
for z,w,l in((-1.9,.16,.42),(-.45,.22,.60),(1.55,.20,.44)):
    f=at(z);y=f[3]+f[2]*1.0;box('hatch',(0,y+.02,z),(w,.07,l),'hull',.02);box('hatcht',(0,y+.062,z),(w*.72,.02,l*.8),'steel',.006)
C=[];
for i in range(13):
    t=i/12;z=-1.62+.85*t;h=sin(pi*t**.8)**.7 if 0<t<1 else .03;f=at(z);C.append(ring(z,.03+.12*h,.03+.15*h,0,f[3]+f[2]*.9,2.1,28))
loft('blister',C,'glass',(True,True),60)
for s in(-1,1):
    for q,r in((.62,.011),(.50,.008)):
        tube('rail',[(s*(at(z)[1]*cos(q)+.03),at(z)[3]+at(z)[2]*sin(q)*1.12+.03,z) for z in(-3.0,-2.2,-1.2,0,1.2,2.4)],r,'steel',7,5)
    for z in(-2.6,-1.7,-.8,.1,1.0,1.9): 
        f=at(z);rod('stan',(s*(f[1]*cos(.62)),f[3]+f[2]*sin(.62),z),(s*(f[1]*cos(.62)+.035),f[3]+f[2]*sin(.62)*1.12+.06,z),.008,'steel',6)
    # foil-wrapped stores slung under the waist
    lathe('store',[(-.42,.02),(-.40,.07),(-.30,.105),(.75,.105),(.85,.07),(.87,.02)],'foil',s*.24,-.09,24,40,ends=(True,True)); 
    for z in(-.15,.60): band('storeb',z,.107,.035,.012,'gold',s*.24,-.09,24)
    # leeboard frames: the light keel sits in these
    tube('lee',[(s*.10,-.02,.0),(s*.85,-.42,.05),(s*1.32,-.98,.35)],.022,'gold',10); tube('lee2',[(s*.10,-.02,1.3),(s*.80,-.42,1.25),(s*1.32,-.98,.35)],.016,'steel',8)
    rod('lamp',(s*.12,.44,2.55),(s*.12,.52,2.62),.012,'gold',8)
# stern lantern
lathe('lant',[(2.66,.05),(2.70,.075),(2.74,.075),(2.741,.01)],'gold',0,.62,20,ends=(True,True));sphere('lantl',(0,.62,2.80),.062,'lamp',20,12);lathe('lantc',[(2.84,.07),(2.88,.05),(2.93,.01)],'gold',0,.62,20,ends=(True,True));rod('lantp',(0,.40,2.5),(0,.62,2.68),.018,'gold',10)
# --- mast: a truss, tapering
M=(0,.6)
def mastr(y):return .085-.055*(y-.4)/3.35
for k in range(3):
    a=2*pi*k/3+pi/2; rod('mchord',(mastr(.4)*cos(a),.40,.6+mastr(.4)*sin(a)),(mastr(3.75)*cos(a),3.75,.6+mastr(3.75)*sin(a)),.016,'bone',10)
ys=[.45+.165*i for i in range(20)]
for i,(y0,y1) in enumerate(zip(ys,ys[1:])):
    for k in range(3):
        a=2*pi*k/3+pi/2;b=2*pi*((k+1)%3)/3+pi/2; rod('mweb',(mastr(y0)*cos(a),y0,.6+mastr(y0)*sin(a)),(mastr(y1)*cos(b),y1,.6+mastr(y1)*sin(b)),.007,'steel',6)
for y in(.46,1.9,3.32,3.72): 
    R=[]
    for k in range(25):
        a=2*pi*k/24;r=mastr(y)+.02;R.append((r*cos(a),y,.6+r*sin(a)))
    tube('mband',R,.018,'gold',8,1,False)
rod('truck',(0,3.72,.6),(0,4.05,.6),.012,'steel',8);sphere('truckb',(0,4.06,.6),.028,'lamp',14,8)
# standing rigging
for p,q in(((0,3.66,.6),(0,.47,-4.33)),((0,3.66,.6),(0,.50,2.6)),((0,3.30,.6),(0,.46,-2.9))): rod('stay',p,q,.0065,'steel',6)
for s in(-1,1):
    for z in(-.1,.45,1.05,1.5): rod('shroud',(s*.03,3.30,.6),(s*.29,.33,z),.0055,'steel',6)
# --- everything that swings with the sail (pivot 0,1.9,.65)
part('sail')
def boom(name,y,w,z,r,mat='bone'):
    P=[];n=12
    tube(name,[(-w,y,z+.0),(-w*.5,y+.02,z-.02),(0,y+.03,z-.03),(w*.5,y+.02,z-.02),(w,y,z)],r,mat,14,6)
    for s in(-1,1):
        rod('cap',(s*(w-.02),y,z),(s*(w+.07),y,z),r*1.35,'gold',14); 
        for f in(.25,.5,.75): rod('bb',(s*w*f-.03,y+.02,z-.01),(s*w*f+.03,y+.02,z-.01),r*1.25,'gold',14)
boom('yard',3.36,3.78,.47,.042); boom('foot',.52,3.25,.47,.034)
for s in(-1,1):
    rod('lift',(0,3.70,.56),(s*1.9,3.39,.46),.006,'steel',6);rod('lift',(0,3.70,.56),(s*3.7,3.38,.47),.006,'steel',6)
    rod('sheet',(s*3.2,.52,.47),(s*.25,.34,2.2),.006,'steel',6); rod('brace',(s*3.7,3.36,.47),(s*.18,.48,2.5),.005,'steel',6)
    rod('jack',(s*3.72,3.34,.47),(s*3.2,.54,.47),.007,'steel',6)
finish('sail')
