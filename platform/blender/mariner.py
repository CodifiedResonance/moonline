# Mariner: the made machines with Edition II's own damage, and Mars
import worlds,subprocess,sys,os,re
import atoms_page
def build(src):
    s=src
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
    # everything Echo has that is not Venus, taken from Echo so the two cannot part company
    e=open('echo.py').read();i=e.index('    # ---- the machine shows its own damage');j=e.index('    # ---- Venus');shared=e[i:j]
    s=worlds.machines(s,"""{   // a brown sky, brighter where the sun is, and a ground that gives some of it back. the sun itself is the scene's own light
    dome:[[0.40,0.29,0.20],[0.50,0.36,0.25]],ground:[0.105,0.062,0.036],light:function(){return MARSL;}}""",7)
    s=re.sub(r'machines\.js\?v=\d+"','machines.js?v=7"',s)
    R("let phase='grid';","let MARSL=0.9;   // how lit the moment is\nlet phase='grid';")
    i=s.index('<script src="../machines/machines.js?v=');s=s[:i]+'<script src="../machines/gentle.js?v=1"></script>\n'+s[i:];i=s.index('</script>',s.index('<script src="../machines/machines.js?v='))+9
    s=s[:i]+'\n<script src="../machines/sky.js?v=4"></script>\n<script src="../machines/mars.js?v=1"></script>'+s[i:]
    s=worlds.arrive(s)
    ns={'R':R,'s':s}
    code='def f(R,box):\n'+shared;exec(code,ns);ns['f'](R,None)
    # ---- Mars
    R("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS2=viewS;\n");R("function placeWorld(","let SKYS2=0;\nfunction placeWorld(")
    R("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);",2)
    R("const m=new THREE.Mesh(colGeo,colMat);scene.add(m);a={mesh:m};}","const m=new THREE.Mesh(colGeo,colMat);m.frustumCulled=false;scene.add(m);a={mesh:m};}")
    a="side:(THREE.DoubleSide!==undefined?THREE.DoubleSide:2)}));scene.add(mesh);sp={mesh:mesh};}\n";R(a,a+"  if(window.MOONMARS&&window.MOONMARS.devil)window.MOONMARS.devil(sp.mesh);\n")
    R("const colMat=","let colMat=")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONSKY){window.MOONSKY.begin('mariner',{scene:scene,renderer:renderer,stars:[],motes:[dust.material],light:function(){return 1;},busy:function(){return phase!=='grid'&&phase!=='done';}});
  const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS2,cam);};}}catch(e){}
try{if(window.MOONMACHINES)window.MOONMACHINES.stones('mars',{geos:astGeos,mat:astMat,live:function(){return asteroids.filter(function(a){return !a.col;}).concat(astFree);}});}catch(e){}
try{if(window.MOONMARS){
  const FIRE={ship:[1.0,0.60,0.30],pendulum:[0.16,0.62,0.56],sail:[0.34,0.32,0.28],trawler:[0.85,0.40,0.14]},fr=[0,0,0,0,0,0],me=new THREE.Vector4();
  window.MOONMARS.begin({scene:scene,renderer:renderer,finish:FINISH,floor:FLOOR,rim:RIM,centre:canyonC,width:canyonW,plain:[wallL,wallR,floorM,marsSun,marsHalo,phobos,deimos,stars1,stars2,galaxy].concat(nebula?[nebula]:[]),stone:astMat,
    busy:function(){return phase!=='grid'&&phase!=='done';},sun:function(){return sun.position;},things:function(){return asteroids;},
    mesa:{geo:colGeo,set:function(m){colFree.concat(asteroids).forEach(function(a){if(a.mesh.material===colMat)a.mesh.material=m;});colMat=m;}},devil:{geo:plmGeo},
    me:function(){const p=player||racers[sel];if(!p||!p.mesh)return null;const q=p.mesh.position;return me.set(q.x,q.y,q.z,phase==='grid'?0:(p.def.radius||1.4)*0.9);},
    dim:function(L,on){   // the machine stands in the same light as the canyon
      const k=clamp(0.26+L[11]*1.05+on*L[10]*0.16,0.30,1.0);MARSL=k;sun.color.setRGB(1.0,0.87,0.72);sun.intensity=Math.min(1.9,L[10]*0.95+0.45*L[14])*Math.max(on,L[14]*0.8)+0.02;   // the last light is behind you, and full on the machine
      ambientL.intensity=0.10+0.35*L[11];ambientL.color.setRGB(0.42,0.33,0.26);warmL.intensity=0.05+0.12*L[11];warmL.color.setRGB(0.55,0.36,0.22);
      const d=0.22+0.62*Math.min(1,L[11]+on*0.30);dust.material.color.setRGB(0.82*d,0.62*d,0.45*d);iceMat.color.setRGB((0.55+L[1])*d,(0.46+L[2])*d,(0.38+L[3])*d);},
    fire:function(){   // the canyon is lit by what you are burning
      const p=player||racers[sel];if(!p||!p.mesh)return null;const c=FIRE[p.def.key]||FIRE.ship,b=phase==='grid'?0.4:(phase==='done'?Math.max(0,1-doneT/1.4)*0.6:0.7+(playerBoosting?0.8:0));
      const q=p.mesh.position;fr[0]=q.x;fr[1]=q.y;fr[2]=q.z+6.5;const g=b*0.85*(0.93+0.07*Math.sin(t*41.0)*Math.sin(t*23.0));fr[3]=c[0]*g;fr[4]=c[1]*g;fr[5]=c[2]*g;return fr;}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONMARS.frame(SKYS2,cam);};}}catch(e){}"""+s[j:]
    # ---- an easier start on a weak card (gentle.js)
    s=GENTLE(s)
    s=s.replace('sky.js?v=4','sky.js?v=3');s=atoms_page.go(s);s=s.replace('sky.js?v=3','sky.js?v=4')
    R("(!window.MOONVENUS||!!window.MOONVENUS.ready);}","(!window.MOONMARS||!!window.MOONMARS.ready);}")
    return s
def GENTLE(s):
    g=[("antialias:true","antialias:!window.MOONLITE"),("postRT.samples=4","postRT.samples=window.MOONLITE?2:4"),("Math.min(window.devicePixelRatio||1,2)","Math.min(window.devicePixelRatio||1,window.MOONLITE?1:2)")]
    for a,b in g:
        print('gentle',s.count(a),a);s=s.replace(a,b)
    return s
if __name__=='__main__':
    src=subprocess.run(['git','-C','/home/claude/moonline','show','bd7e89a:mariner/index.html'],capture_output=True,text=True).stdout
    s=build(src);open('/home/claude/moonline/mariner/index.html','w').write(s);print('mariner',len(s))
    i=s.index('/*GAME*/');open('/tmp/g_mar.js','w').write(s[i:s.index('</script>',i)])
