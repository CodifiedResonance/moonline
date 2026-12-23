import sys
import patch2
def machines(s,world,ver):
    src=open('/home/claude/vec/patch.py').read();i=src.index("def rep(");j=src.index("os.makedirs('/home")
    ns={'s':s};exec(src[i:j],ns);s=ns['s']
    a="return phase!=='grid'&&phase!=='done';})"
    assert s.count(a)==1;return s.replace(a,a[:-1]+(','+world if world else '')+')')
PRE=''.join('<link rel="preload" as="%s" crossorigin href="../machines/%s"%s>\n'%(a,h,m) for a,h,m in(
 [('fetch','ship.bin?v=3','')]+[('image','ship-%s.webp?v=3'%n,' media="(pointer: fine)"') for n in('color','orm','normal','glow')]+[('image','ship-%s-1k.webp?v=3'%n,' media="(pointer: coarse)"') for n in('color','orm','normal','glow')]))
def arrive(s):   # the machine you are shown first is asked for first, and glides in when it lands
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
    rep('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>',PRE+'<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>')
    rep("window.MOONMACHINES.fit(key,g);}catch(e){}","{window.MOONMACHINES.fit(key,g);g.userData.arrive=function(){try{if(phase==='grid'&&VEHICLES[sel].key===key)BAY.slide[sel]=9;}catch(e){}};}}catch(e){}")
    i=s.index("return phase!=='grid'&&phase!=='done';}")+len("return phase!=='grid'&&phase!=='done';}")
    F="first:function(){try{return VEHICLES[sel].key;}catch(e){return 'ship';}}"
    if s[i:i+2]==',{':s=s[:i+2]+F+','+s[i+2:]
    else:
        assert s[i]==')',s[i:i+9];s=s[:i]+',{'+F+'}'+s[i:]
    return s
class Opt:pass
def scars(s,skip=(),**k2):
    # patch2 anchors that a world may not have
    fake={'visitor':"  crash(1.3,0); burst(p.x,p.y,p.s);\n"}
    add=''
    for k in skip: s+=fake[k]; add+=fake[k]
    s=patch2.patch(s,**k2)
    for k in skip:
        i=s.rindex(fake[k].rstrip('\n'));s=s[:i].rstrip('\n')+'\n'
    return s
DECK=('ironlight',)
STONES={'crossing':'rock','ringfall':'ice'}
CLOUDS={'ironlight':dict(star='star.position',light='lightLevel',warm='(0.35+warmLvl*0.75)',plume='c27a',col='column(mesh,4.6)',extra="boil:function(){return (warmLvl-0.72)/0.38;}"),
'behemoth':dict(star='star.position',light='(0.35+lightLevel*0.5)',warm='1',plume='aebef0',col='swell(mesh,[0.42,0.52,1.0])',extra="pal:{star:[1.0,0.60,0.46],below:[0.050,0.066,0.150],air:[0.42,0.54,1.0],airK:5,core:[0.020,0.028,0.080],rain:[0,0,0]}"),
'well':dict(star='holeGrp.position',light='(0.30+lightLevel*0.75)',warm='1',plume='ffd9a0',col='swell(mesh,[1.0,0.62,0.30])',extra="pal:{star:[0.62,0.34,0.16],below:[0.16,0.045,0.010],air:[1.0,0.6,0.35],airK:0.5,core:[0.85,0.20,0.030],rain:[0.8,0.28,0.06]}")}
def stones(name,s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
    rep("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);\n","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);m.rotation.set(Math.random()*6.28,Math.random()*6.28,Math.random()*6.28);\n")
    a="window.MOONMACHINES.begin("
    i=s.index(a);j=s.index("}catch(e){}",i);s=s[:j]+"if(window.MOONMACHINES)window.MOONMACHINES.stones('%s',{geos:astGeos,mat:astMat,live:function(){return asteroids.concat(astFree);}});"%STONES[name]+s[j:]
    return s
def clouds(name,s):
    c=CLOUDS[name]
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
    rep("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);\n","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);if(window.MOONMACHINES)window.MOONMACHINES.cloud(m);\n")
    pm="const mesh=new THREE.Mesh(plmGeo,matGlow(0x%s,0));"%{'c27a':'ffc27a'}.get(c['plume'],c['plume'])
    rep(pm,pm+"if(window.MOONMACHINES)window.MOONMACHINES.%s;"%c['col'])
    rep("function placeRacers(viewS,dt){\n","function placeRacers(viewS,dt){\n  if(window.MOONMACHINES)window.MOONMACHINES.frame();\n")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)
    s=s[:j]+"if(window.MOONMACHINES)window.MOONMACHINES.clouds('iron',{geos:astGeos,live:function(){return asteroids.concat(astFree);},star:function(){return %s;},light:function(){return %s;},warm:function(){return %s;},fog:scene.fog%s});"%(c['star'],c['light'],c['warm'],','+c['extra'] if c.get('extra') else '')+s[j:]
    return s
def clouds_below(s):   # Ringfall: Saturn's own cloud tops, only when the rings let go of you
    i=s.index('<script src="../machines/machines.js?v=');i=s.index('</script>',i)+9
    s=s[:i]+'\n<script src="../machines/deck.js?v=2"></script>'+s[i:]
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONDECK){const sd=new THREE.Vector3(0.1530,0.2079,-0.9661);window.MOONDECK.begin({scene:scene,renderer:renderer,surface:clouds,dir:function(){return sd;},light:function(){return 0.85;},glare:function(){return 0;},busy:function(){return phase!=='grid'&&phase!=='done';},
  pal:{uHc:[0.20,0.125,0.066],uA0:[0.42,0.33,0.22],uA1:[0.92,0.80,0.60],uSk:[1.0,0.93,0.80],uH0:[0.020,0.015,0.010],uH1:[0.80,0.60,0.38],uH2:[1.0,0.82,0.58]},
  look:function(s){const k=clamp((s-22600)/(FINISH-22600),0,1);return [s,s<22600?-2000:lerp(-760,-62,Math.pow(k,0.8)),230,0.0,0.55];}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONDECK.frame(SKYS,cam);};}}catch(e){}"""+s[j:]
    return s
def deck(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
    i=s.index('machines.js?v=');i=s.index('</script>',i)+9;j=s.rindex('<script',0,i);src=s[j:i]
    import re
    s=s[:i]+'\n'+re.sub(r'machines\.js\?v=\d+','deck.js?v=2',src)+s[i:]
    rep("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  DECKS=viewS;\n")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"\nlet DECKS=0;\ntry{if(window.MOONDECK){window.MOONDECK.begin({scene:scene,renderer:renderer,surface:surface,star:star,halo:starHalo,behind:[],motes:[iceMat,dust.material],light:function(){return lightLevel;},glare:function(){return glareLvl;},busy:function(){return phase!=='grid'&&phase!=='done';}});\n  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONDECK.frame(DECKS,cam);};}}catch(e){}"+s[j:]
    return s
SKY={
'crossing':"{scene:scene,renderer:renderer,galaxy:galaxy,galaxyDim:0.6,sunGlow:sunGlow,stars:[stars1,stars2],moon:moon,planet:planet,pring:pring,home:home,deck:deck,gantry:worldObjs.map(function(q){return q.mesh;}).filter(function(m){const p=m.geometry.parameters;return (p.width===0.8&&p.height===11)||p.width===33.6;}),motes:[dust.material],noGov:1,light:function(){return 1;}",
'ironlight':"{scene:scene,renderer:renderer,galaxy:galaxy,galaxyDim:0.45,sunGlow:sunGlow,stars:[stars1,stars2],motes:[],light:function(){return lightLevel;}",
'ringfall':"{scene:scene,renderer:renderer,galaxy:galaxy,galaxyDim:0.5,sunGlow:null,stars:[stars1,stars2],saturn:saturn,farRing:farRing,sheetTop:sheetTop,sheetBot:sheetBot,shadowBand:shadowBand,daphnis:daphnis,sun:sun,astGeos:astGeos,astMat:astMat,motes:[dust.material],den:function(s){return sectionAt(s).den;},light:function(){return lightLevel;}",
'behemoth':"{scene:scene,renderer:renderer,galaxy:galaxy,galaxyDim:0.55,sunGlow:sunGlow,stars:[stars1,stars2],planet:planet,star:star,halo:starHalo,motes:[iceMat,dust.material],threads:{list:ribbons,rgb:[0.34,0.42,0.95]},den:function(){return denLvl;},wind:function(){return windX||0;},t:function(){return t;},light:function(){return lightLevel;}",
'well':"{scene:scene,renderer:renderer,hole:holeGrp,shadow:shadow,photonRing:photonRing,diskGrp:diskGrp,arc:arc,arc2:arc2,starsOld:[stars1,stars2,galaxy,sunGlow],motes:[iceMat,dust.material],seam:horizonSeam,deep:deepLine,threads:{list:ribbons,rgb:[1.0,0.55,0.25]},light:function(){return lightLevel;}",
}
def sky(name,s,ver=1):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
    import re
    i=s.index('<script src="../machines/machines.js?v=');i=s.index('</script>',i)+9
    s=s[:i]+'\n<script src="../machines/sky.js?v=%d"></script>'%ver+s[i:]
    rep("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS=viewS;\n")
    rep("function placeWorld(","let SKYS=0;\nfunction placeWorld(")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    fr="const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS,cam);};"
    s=s[:j]+"\ntry{if(window.MOONSKY){window.MOONSKY.begin('%s',%s,busy:function(){return phase!=='grid'&&phase!=='done';}});\n  "%(name,SKY[name])+fr+"}}catch(e){}"+s[j:]
    return s
W={
'ironlight':dict(skip=('visitor',),kw=dict(rattle='0.28',cut="p.cut=2.5;p.burnT=0;reactorCut();"),world="""{   // the star is ahead, blue-white and enormous; the ground below glows by itself, night or day
    ground:[0.46,0.125,0.045],side:{d:[0.20,0.14,-0.97],c:[0.95,1.02,1.12],w:0.93},bright:1,light:function(){return 0.22+0.78*lightLevel;}}"""),
'behemoth':dict(skip=('visitor',),kw=dict(rattle='0.26'),world="""{   // a red dwarf, small and patient, and the blue of the gas all round you
    ground:[0.016,0.021,0.046],side:{d:[0.17,0.13,-0.98],c:[0.62,0.20,0.10],w:0.955},light:function(){return 0.45+0.55*lightLevel;}}"""),
'well':dict(skip=('visitor',),kw=dict(rattle='0.3'),world="""{   // no star here. what light there is comes off the disk, from below and ahead
    ground:[0.090,0.055,0.026],side:{d:[0.0,-0.10,-1.0],c:[0.95,0.66,0.38],w:0.93},light:function(){return 0.35+0.65*lightLevel;}}"""),
'ringfall':dict(skip=('visitor',),world="""{   // Saturn's light: the ring below throws it up at you, the planet stands to port, and in its shadow there is almost none
    ground:[0.40,0.355,0.275],side:{d:[-0.55,-0.10,-0.83],c:[0.30,0.26,0.19],w:0.80},bright:1,light:function(){return lightLevel;}}"""),
}
VER=5
def world(name,s,ver=VER):
    if name in('crossing','ringfall'):s=s.replace('machines.js?v=3','machines.js?v=%d'%ver)          # crafts and scars are live there already
    else:
        if name=='well':s=s.replace("player.rattle=0.3;   // rocked","player.rattle=0.3;\n  // rocked")
        c=W[name];s=scars(machines(s,c['world'],ver),c['skip'],**c.get('kw',{}));s=s.replace('machines.js?v=2','machines.js?v=%d'%ver)
        if name in CLOUDS:s=clouds(name,s)
        elif name in STONES:s=stones(name,s)
        if name in DECK:s=deck(s)
    if name=='ironlight':
        assert s.count('rock throws heat back')>=1;s=s.replace('rock throws heat back','deep throws heat back')
    if name=='ringfall':
        a="const mesh=new THREE.Mesh(spkGeo,matGlow(0x9aa0c2,0));";assert s.count(a)==1;s=s.replace(a,a+"if(window.MOONSKY)window.MOONSKY.smudge(mesh);")
        a="ground:[0.40,0.355,0.275],side:{d:[-0.55,-0.10,-0.83],c:[0.30,0.26,0.19],w:0.80},bright:1,";assert s.count(a)==1
        s=s.replace(a,"sun:[-0.45,0.72,-0.30],ground:[0.150,0.130,0.100],side:{d:[-0.42,0.30,-0.85],c:[0.34,0.27,0.17],w:0.90},bright:0,")
        a="light:function(){return lightLevel;}}";assert s.count(a)==1;s=s.replace(a,"light:function(){return 0.24+0.76*lightLevel;}}")   # Saturn's own edge still lights you
        a="sunGlow.position.set(3200,1700,-10500);";assert a in s;s=s.replace(a,a+"sunGlow.visible=!window.MOONSKY;")
    # what flies off when you are struck
    a="  if(phase==='race'){const ax=o?Math.abs(o.x-player.x):0";assert s.count(a)==1,s.count(a)
    s=s.replace(a,"  if(window.MOONSKY&&o)window.MOONSKY.strike((player.x+o.x)/2,(player.y+o.y)/2,player.s+3,player.x>=o.x?1:-1,sz,player.speed);\n"+a)
    s=arrive(s)
    # VEIL: the glare comes in from the edges of sight. it does not lie over the dark
    s=s.replace('opacity:0;background:#fff0d2}','opacity:0;background:radial-gradient(ellipse 78% 78% at 50% 46%,rgba(255,226,182,0) 38%,rgba(255,214,160,0.62) 145%)}')
    if name=='ringfall':s=clouds_below(s)
    if name in SKY:s=sky(name,s)
    return s
if __name__=='__main__':
    import os,shutil
    for n in sys.argv[1:]:
        os.makedirs('site/'+n,exist_ok=True);s=world(n,open('/home/claude/moonline/%s/index.html'%n).read());open('site/%s/index.html'%n,'w').write(s)
        i=s.index('/*GAME*/');open('/tmp/g_%s.js'%n,'w').write(s[i:s.index('</script>',i)]);print(n,len(s))
    for f in('machines.js','deck.js','sky.js'):shutil.copy(f,'site/machines/'+f)
