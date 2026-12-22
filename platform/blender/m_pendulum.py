from lib import *
# PENDULUM: a clock movement that flies. what you see from behind is its face.
Y=.35
# --- the works: drum, bezels, bridges
lathe('drum',[(-.34,.30),(-.34,.74),(-.31,.80),(-.27,.85),(.27,.85),(.31,.80),(.34,.74),(.34,.70)],'bone',seg=96,smooth=28)
for z in(-.20,.20): band('dband',z,.846,.07,.028,'bronze',seg=96)
lathe('dial',[(.335,.72),(.30,.70),(.285,.66),(.285,.05)],'bone',seg=96,smooth=20)
lathe('dialF',[(-.285,.05),(-.285,.66),(-.30,.70),(-.335,.72)],'bone',seg=96,smooth=20)
band('bezel',.335,.70,.05,.05,'bronze',seg=96); band('bezelF',-.335,.70,.05,.05,'bronze',seg=96)
hexbolts(.352,.775,12,'bronze',s=.020,h=.02)
for i in range(60):   # sixty marks, every fifth one lit
    a=2*pi*i/60; L=.10 if i%5==0 else .05
    box('mark',(.62*cos(a)-(0 if i%5 else .02)*cos(a),.62*sin(a)-(0 if i%5 else .02)*sin(a),.290),(L,.012 if i%5 else .026,.014),'lamp' if i%5==0 else 'bronze',0,Matrix.Rotation(a,3,'Z'))
for i in range(24):   # knurl round the drum
    a=2*pi*i/24; box('knurl',(.858*cos(a),.858*sin(a),0),(.05,.05,.22),'bronze',.012,Matrix.Rotation(a,3,'Z'))
# pillars and skeleton bridge on the aft face
for a in(.55,2.59,3.69,5.73):
    x,y=.50*cos(a),.50*sin(a); rod('pillar',(x,y,.28),(x,y,.56),.045,'bronze',16); lathe('pcap',[(.55,.03),(.55,.07),(.575,.075),(.60,.06),(.605,.02)],'steel',x,y,18,ends=(True,True))
tube('bridge',[(.50*cos(.55),.50*sin(.55),.56),(.22,.10,.57),(-.22,.10,.57),(.50*cos(2.59),.50*sin(2.59),.56)],.045,'bone',12)
tube('bridge',[(.50*cos(5.73),.50*sin(5.73),.56),(.20,-.12,.57),(-.20,-.12,.57),(.50*cos(3.69),.50*sin(3.69),.56)],.045,'bone',12)
lathe('jewel',[(.56,.12),(.60,.115),(.62,.09),(.60,.07),(.58,.02)],'bronze',seg=32); sphere('ruby',(0,0,.60),.06,'lamp',20,10)
# hairspring: a tight spiral, always wound
P=[]
for i in range(150):
    t=i/149; a=t*2*pi*4.5; r=.13+.34*t; P.append((r*cos(a),r*sin(a),.46))
tube('hair',P,.0085,'steel',6,1,False)
# arbor cage carrying the ring of light and the escapement bearing
for z in(-.40,.40): lathe('cage',[(z-.03,.93),(z-.03,.99),(z,1.01),(z+.03,.99),(z+.03,.93),(z,.915),(z-.03,.93)],'bronze',seg=96)
for i in range(12):
    a=2*pi*i/12+.13; rod('cagebar',(.965*cos(a),.965*sin(a),-.40),(.965*cos(a),.965*sin(a),.40),.024,'steel',10)
lathe('litring',[(.425,.995),(.432,.985),(.432,.955),(.425,.945)],'lamp',seg=96)
# --- regulator fins: bone blades, bronze spine
def foil(zl,zt,th,n=11):
    c=zt-zl;U=[]
    for i in range(n):
        t=(1-cos(pi*i/(n-1)))/2; U.append((zl+c*t,th*(2.6*sqrt(t)*(1-t)*.62+.05*(1-t)+.03)))
    return U
for s in(-1,1):
    R=[];G=[]
    for x,zl,zt,th in((.30,.70,1.72,.10),(.75,.82,1.80,.085),(1.25,1.02,1.92,.06),(1.68,1.28,2.02,.03)):
        y0=-.15+(x-1.0)*.12
        def sec(U):return [(s*x,y0+h,z) for z,h in U]+[(s*x,y0-h,z) for z,h in reversed(U)]
        R.append(sec(foil(zl,zt,th)));G.append(sec(foil(zl-.02,zl+.14,th*.8+.012,8)))
    loft('fin',R,'bone',(True,True),32,flip=(s<0));loft('finedge',G,'bronze',(True,True),40,flip=(s<0))
    for k in range(4):
        x=.62+k*.26;y0=-.15+(x-1)*.12; rod('finrib',(s*x,y0+.07-.012*k,1.02+.07*k),(s*x,y0+.03,1.80+.05*k),.012,'bronze',8)
    tube('finarm',[(s*.62,-.30,.30),(s*.60,-.28,.65),(s*.62,-.20,1.05)],.05,'bronze',14)
    tube('oil',[(s*.45,-.62,.32),(s*.44,-.52,.70),(s*.52,-.27,1.15)],.018,'steel',8)
# --- escapement: turns in ticks
part('esc')
cog('escwheel',0,.13,1.13,1.27,24,.17,'bronze',club=1.5)
for z in(-.075,.075): lathe('escbead',[(z-.012,1.15),(z-.012,1.185),(z,1.195),(z+.012,1.185),(z+.012,1.15)],'steel',seg=96)
spokes('spoke',0,.07,1.0,1.15,12,.055,'bronze')
lathe('eschub',[(-.05,1.015),(-.05,1.05),(.05,1.05),(.05,1.015),(-.05,1.015)],'bronze',seg=96)
hexbolts(.066,1.20,12,'steel',s=.022,ph=.13,h=.02)
# --- the beam: time, carried at both ends
part('beam')
for sx in(-1,1):
    for sy in(-1,1):
        R=[]
        for z,h in((-2.52,.075),(-1.4,.12),(-.4,.155),(.4,.155),(1.4,.12),(2.52,.075)): R.append((sx*h,Y+sy*h,z))
        tube('chord',R,.034,'bronze',12,5)
zs=[-2.4+.3*i for i in range(17)]
def hh(z):return .075+.08*max(0,1-abs(z)/2.5)**.8
for k,(a,b) in enumerate(zip(zs,zs[1:])):
    ha,hb=hh(a),hh(b);f=1 if k%2 else -1
    for sx in(-1,1): rod('web',(sx*ha,Y-f*ha,a),(sx*hb,Y+f*hb,b),.014,'steel',7)
    for sy in(-1,1): rod('web',(-f*ha,Y+sy*ha,a),(f*hb,Y+sy*hb,b),.014,'steel',7)
rod('core',(0,Y,-2.5),(0,Y,2.5),.045,'bone',18)
for e in(-1,1):
    c=(0,Y,e*2.9)
    sphere('bob',c,.46,'bone',64,32)
    band('bobeq',c[2],.452,.07,.030,'bronze',0,Y,64)
    for q in(-.27,.27): band('bobline',c[2]+q,sqrt(.46**2-q*q)-.004,.022,.012,'bronze',0,Y,64)
    band('collar',e*2.36,.17,.12,.07,'bronze',0,Y,48); band('collar2',e*2.20,.14,.05,.035,'steel',0,Y,40)
    lathe('neck',[(min(e*2.34,e*2.52),.13 if e>0 else .24),(max(e*2.34,e*2.52),.24 if e>0 else .13)],'bronze',0,Y,36)
    z=e*3.36
    lathe('nut',[(z-.05,.05),(z-.05,.13),(z-.03,.145),(z+.03,.145),(z+.05,.13),(z+.05,.05)],'bronze',0,Y,8,20,ends=(True,True)); rod('stud',(0,Y,z-.08),(0,Y,z+.13),.035,'steel',14)
    if e>0: lathe('boblit',[(z+.050,.115),(z+.056,.105),(z+.056,.085),(z+.050,.075)],'lamp',0,Y,36)
    for i in range(8):   # timing screws
        zz=e*(.75+i*.18)
        for sx in(-1,1): rod('screw',(sx*hh(zz),Y,zz),(sx*(hh(zz)+.07),Y,zz),.026,'bronze',10)
# the anchor that lets time through one tooth at a time
tube('anchor',[(-.62,1.36,.0),(-.42,1.66,.0),(0,1.78,.0),(.42,1.66,.0),(.62,1.36,.0)],.055,'steel',12)
rod('anchstem',(0,1.72,0),(0,1.98,0),.05,'bronze',14); 
for s in(-1,1):
    box('pallet',(s*.625,1.37,0),(.07,.14,.12),'lamp',.01,Matrix.Rotation(s*.5,3,'Z'))
    tube('fork',[(s*.05,1.74,.10),(s*.12,1.2,.68),(s*.08,.70,.72),(s*.05,Y+.14,.62)],.022,'bronze',10)
rod('forkpin',(-.12,Y+.14,.62),(.12,Y+.14,.62),.03,'steel',10)
# --- train of gears on the aft face
part('gearA'); cog('ga',.40,.05,.17,.235,28,.030,'bronze',.30,.23); spokes('spoke',.40,.035,.04,.18,5,.03,'bronze',.30,.23); lathe('gah',[(.36,.05),(.45,.05),(.47,.03)],'steel',.30,.23,16,ends=(True,True))
part('gearB'); cog('gb',.40,.05,.13,.19,22,.030,'steel',-.28,.27); spokes('spoke',.40,.035,.04,.14,4,.03,'steel',-.28,.27); lathe('gbh',[(.36,.05),(.45,.05),(.47,.03)],'bronze',-.28,.27,16,ends=(True,True))
finish('pendulum')
