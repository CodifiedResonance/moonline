# Crescent: the made machines with Edition II's own damage, and Io
import worlds,subprocess,sys,os,re
import atoms_page
def build(src):
    s=src
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
    # everything Echo has that is not Venus, taken from Echo so the two cannot part company
    e=open('echo.py').read();i=e.index('    # ---- the machine shows its own damage');j=e.index('    # ---- Venus');shared=e[i:j]
    s=worlds.machines(s,"""{   // black sky, a ground that throws some of the light back, most of it from behind. the sun itself is the scene's own light
    dome:[[0.040,0.045,0.060],[0.115,0.115,0.122]],ground:[0.210,0.180,0.115],side:{d:[0.72,0.10,0.68],c:[0.62,0.57,0.47],w:0.62},light:function(){return IOL;}}""",7)
    s=re.sub(r'machines\.js\?v=\d+"','machines.js?v=7"',s)
    R("let phase='grid';","let IOL=0.8;   // how lit the moment is\nlet phase='grid';")
    i=s.index('<script src="../machines/machines.js?v=');s=s[:i]+'<script src="../machines/gentle.js?v=1"></script>\n'+s[i:];i=s.index('</script>',s.index('<script src="../machines/machines.js?v='))+9
    s=s[:i]+'\n<script src="../machines/sky.js?v=6"></script>\n<script src="../machines/io.js?v=1"></script>'+s[i:]
    s=worlds.arrive(s)
    ns={'R':R,'s':s}
    code='def f(R,box):\n'+shared;exec(code,ns);ns['f'](R,None)
    # ---- Io
    R("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS2=viewS;\n");R("function placeWorld(","let SKYS2=0;\nfunction placeWorld(")
    R("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);");R("new THREE.Mesh(astGeos[(Math.random()*3)|0],frostMatH);","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],frostMatH);")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONSKY){window.MOONSKY.begin('crescent',{scene:scene,renderer:renderer,stars:[],motes:[dust.material],light:function(){return 1;},busy:function(){return phase!=='grid'&&phase!=='done';}});
  const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS2,cam);};}}catch(e){}
try{if(window.MOONMACHINES)window.MOONMACHINES.stones('mars',{geos:astGeos,mat:astMat,live:function(){return asteroids.concat(astFree);}});}catch(e){}
try{if(window.MOONIO){
  const FIRE={ship:[1.0,0.60,0.30],pendulum:[0.16,0.62,0.56],sail:[0.34,0.32,0.28],trawler:[0.85,0.40,0.14]},fr=[0,0,0,0,0,0],me=new THREE.Vector4();
  window.MOONIO.begin({scene:scene,renderer:renderer,finish:FINISH,floor:FLOOR,pele:PELE,plain:[ground,jupiter,aurora,stars1,stars2,galaxy].concat(nebula?[nebula]:[],worldObjs.map(function(q){return q.mesh;}).filter(function(m){return m.geometry.type==='RingGeometry';})),stone:astMat,frost:frostMatH,
    busy:function(){return phase!=='grid'&&phase!=='done';},things:function(){return asteroids;},plumes:function(){return plmVis;},
    me:function(){const p=player||racers[sel];if(!p||!p.mesh)return null;const q=p.mesh.position;return me.set(q.x,q.y,q.z,phase==='grid'?0:(p.def.radius||1.4)*0.9);},
    dim:function(vis,lava,flux,L){   // the machine stands in the same light as the ground
      IOL=1.12-0.26*vis+0.24*flux+0.12*lava;if(vis>0.03){sun.position.set(L.x*1000,L.y*1000,L.z*1000);sun.color.setRGB(1.0,0.965,0.90);sun.intensity=2.3*vis;}else{sun.position.set(-360,560,-640);sun.color.setRGB(1.0,0.50,0.27);sun.intensity=0.85*(1-vis/0.03);}   // in the eclipse, the ring\n      ambientL.intensity=0.62-0.36*vis;ambientL.color.setRGB(0.55-0.13*vis,0.44+0.02*vis,0.42+0.16*vis);warmL.intensity=0.05+0.75*lava;warmL.color.setRGB(1.0,0.30,0.08);
      const d=0.20+0.42*vis+0.10*lava;dust.material.color.setRGB(0.92*d,0.88*d,0.74*d);iceMat.color.setRGB(0.55*d,0.55*d,0.52*d);frostMat.color.setRGB(0.36+0.60*vis,0.40+0.57*vis,0.52+0.44*vis);},
    fire:function(){   // the ground is lit by what you are burning
      const p=player||racers[sel];if(!p||!p.mesh)return null;const c=FIRE[p.def.key]||FIRE.ship,b=phase==='grid'?0.4:(phase==='done'?Math.max(0,1-doneT/1.4)*0.6:0.7+(playerBoosting?0.8:0));
      const q=p.mesh.position;fr[0]=q.x;fr[1]=q.y;fr[2]=q.z+6.5;const g=b*0.70*(0.93+0.07*Math.sin(t*41.0)*Math.sin(t*23.0));fr[3]=c[0]*g;fr[4]=c[1]*g;fr[5]=c[2]*g;return fr;}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONIO.frame(SKYS2,cam);};}}catch(e){}"""+s[j:]
    # ---- an easier start on a weak card (gentle.js)
    s=GENTLE(s)
    s=s.replace('sky.js?v=6','sky.js?v=3');s=atoms_page.go(s);s=s.replace('sky.js?v=3','sky.js?v=6')
    R("(!window.MOONVENUS||!!window.MOONVENUS.ready);}","(!window.MOONIO||!!window.MOONIO.ready);}")
    return s
def GENTLE(s):
    g=[("antialias:true","antialias:!window.MOONLITE"),("postRT.samples=4","postRT.samples=window.MOONLITE?2:4"),("Math.min(window.devicePixelRatio||1,2)","Math.min(window.devicePixelRatio||1,window.MOONLITE?1:2)")]
    for a,b in g:
        print('gentle',s.count(a),a);s=s.replace(a,b)
    return s
if __name__=='__main__':
    src=subprocess.run(['git','-C','/home/claude/moonline','show','eb7d6a5:crescent/index.html'],capture_output=True,text=True).stdout
    s=build(src);open('/home/claude/moonline/crescent/index.html','w').write(s);print('crescent',len(s))
    i=s.index('/*GAME*/');open('/tmp/g_cre.js','w').write(s[i:s.index('</script>',i)])
