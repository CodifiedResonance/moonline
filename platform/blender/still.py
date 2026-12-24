# Still: PHONON, MISER and MEISSNER, made at last, and the Boomerang Nebula
import worlds,subprocess,sys,os,re
import atoms_page
def build(src):
    s=src
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
    # everything Echo has that is not Venus, taken from Echo so the two cannot part company
    e=open('echo.py').read();i=e.index('    # ---- the machine shows its own damage');j=e.index('    # ---- Venus');shared=e[i:j]
    s=worlds.machines(s,"""{   // almost nothing to see by. starlight, then a grey light that has been scattered so often it comes from everywhere, then the star
    fleet:['phonon','miser','meissner'],dome:[[0.078,0.088,0.108],[0.150,0.165,0.196]],ground:[0.060,0.066,0.080],side:{d:[-0.42,0.74,0.36],c:[0.88,0.96,1.10],w:0.80},light:function(){return COLDL;},star:function(){return window.MOONCOLD;}}""",8)
    s=re.sub(r'machines\.js\?v=\d+"','machines.js?v=8"',s)
    for a,k in(('Phonon','phonon'),('Miser','miser'),('Meissner','meissner')):R('build:build%s}'%a,"build:made(build%s,'%s')}"%(a,k))
    R("let phase='grid';","let COLDL=0.9;   // how lit the moment is\nlet phase='grid';")
    i=s.index('<script src="../machines/machines.js?v=');s=s[:i]+'<script src="../machines/gentle.js?v=1"></script>\n'+s[i:];i=s.index('</script>',s.index('<script src="../machines/machines.js?v='))+9
    s=s[:i]+'\n<script src="../machines/cold.js?v=1"></script>\n<script src="../machines/sky.js?v=9"></script>\n<script src="../machines/nebula.js?v=1"></script>'+s[i:]
    s=worlds.arrive(s);n=s.count('href="../machines/ship');assert n==9,n;s=s.replace('href="../machines/ship','href="../machines/phonon')
    ns={'R':R,'s':s}
    code='def f(R,box):\n'+shared;exec(code,ns);ns['f'](R,None)
    # their own names for their own wounds
    R("  trawler:{nose:'intake ring',hull:'spine',wing:'vane',drive:'engine'}};","  trawler:{nose:'intake ring',hull:'spine',wing:'vane',drive:'engine'},\n  phonon:{nose:'crystal claws',hull:'hub ring',wing:'lattice arm',drive:'light drive'},miser:{nose:'front frame',hull:'foil',wing:'cold plate',drive:'nozzle'},meissner:{nose:'ring jacket',hull:'cooling line',wing:'winding',drive:'aft coil'}};")
    # ---- the nebula
    R("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS2=viewS;\n");R("function placeWorld(","let SKYS2=0;\nfunction placeWorld(")
    R("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);m.rotation.set(Math.random()*6.28,Math.random()*6.28,Math.random()*6.28);")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONSKY){window.MOONSKY.begin('still',{scene:scene,renderer:renderer,stars:[],motes:[dust.material],light:function(){return 1;},busy:function(){return phase!=='grid'&&phase!=='done';}});
  const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS2,cam);};}}catch(e){}
try{if(window.MOONMACHINES)window.MOONMACHINES.stones('knot',{geos:astGeos,mat:astMat,live:function(){return asteroids.concat(astFree);}});}catch(e){}
try{if(window.MOONCOLD){
  const me=new THREE.Vector3();
  window.MOONCOLD.begin({scene:scene,renderer:renderer,plain:[stars1,stars2,galaxy,DARK,starGlow].concat(PUFFS.map(function(q){return q.m;}),scene.children.filter(function(c){return c.material===iceMat||(c.geometry&&c.geometry.parameters&&c.geometry.parameters.radius===15500);})).filter(Boolean),stone:astMat,
    busy:function(){return phase!=='grid'&&phase!=='done';},knots:function(){return asteroids;},
    me:function(){const p=player||racers[sel];if(!p||!p.mesh)return null;const q=p.mesh.position;return me.set(q.x,q.y+0.6,q.z-1.5);},
    dim:function(E,L,d,D){   // the machine stands in what light there is. at the start, almost none. at the end, a star
      const bay=phase==='grid';COLDL=bay?1.1:clamp(0.84+E*0.36,0.8,1.2);if(bay)sun.position.set(-420,420,-160);else sun.position.set(d.x*900,d.y*900+30,d.z*900);if(bay)sun.color.setRGB(0.88,0.94,1.0);else sun.color.setRGB(L[0],L[1],L[2]);sun.intensity=bay?2.1:2.9*E;
      ambientL.intensity=0.30+0.22*D[3];ambientL.color.setRGB(0.42+0.2*D[9],0.47,0.56-0.2*D[9]);warmL.intensity=0.5*D[9]*E;const u=0.26+0.50*E+0.2*D[3]-(bay?0.16:0);dust.material.color.setRGB((0.72+0.28*D[9])*u,0.82*u,(0.98-0.35*D[9])*u);}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONCOLD.frame(SKYS2,cam);};}}catch(e){}"""+s[j:]
    # ---- an old flaw on a narrow screen: RESTART ran into SOUND OFF
    R("#btnRestart{right:150px;display:none}","#btnRestart{right:184px;display:none}")
    R("#btnRestart{right:128px}#btnSound{right:62px}}","#btnRestart{right:152px}#btnSound{right:62px}}")
    R("#btnComms{right:214px}","#btnComms{right:238px}")
    # ---- an easier start on a weak card (gentle.js)
    s=GENTLE(s)
    hum="{ship:0.13,pendulum:0.03,sail:0,trawler:0.09,phonon:0.04,miser:0.05,meissner:0.04}";R(hum,"{ship:0.13,pendulum:0.03,sail:0,trawler:0.09}");k=s.index("[VEHICLES[sel].key]||0.06,false,false);");k2=s.index("\n",k);tail=s[k+len("[VEHICLES[sel].key]||0.06,false,false);"):k2];s=s[:k2-len(tail)]+s[k2:]
    s=s.replace('sky.js?v=9','sky.js?v=3');s=atoms_page.go(s);s=s.replace('sky.js?v=3','sky.js?v=9')
    R("{ship:0.13,pendulum:0.03,sail:0,trawler:0.09}",hum)
    R("(!window.MOONVENUS||!!window.MOONVENUS.ready);}","(!window.MOONCOLD||!!window.MOONCOLD.ready);}")
    return s
def GENTLE(s):
    g=[("antialias:true","antialias:!window.MOONLITE"),("postRT.samples=4","postRT.samples=window.MOONLITE?2:4"),("Math.min(window.devicePixelRatio||1,2)","Math.min(window.devicePixelRatio||1,window.MOONLITE?1:2)")]
    for a,b in g:
        print('gentle',s.count(a),a);s=s.replace(a,b)
    return s
if __name__=='__main__':
    src=subprocess.run(['git','-C','/home/claude/moonline','show','cda05dd:still/index.html'],capture_output=True,text=True).stdout
    s=build(src);open('/home/claude/moonline/still/index.html','w').write(s);print('still',len(s))
    i=s.index('/*GAME*/');open('/tmp/g_stl.js','w').write(s[i:s.index('</script>',i)])
