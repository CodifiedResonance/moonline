# Fathom: the made machines with Edition II's own damage, and Neptune
import worlds,subprocess,sys,os,re
import atoms_page
def build(src):
    s=src
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
    # everything Echo has that is not Venus, taken from Echo so the two cannot part company
    e=open('echo.py').read();i=e.index('    # ---- the machine shows its own damage');j=e.index('    # ---- Venus');shared=e[i:j]
    s=worlds.machines(s,"""{   // daylight a nine-hundredth of ours, from behind, out of a pale sky. then hardly any
    dome:[[0.150,0.200,0.225],[0.085,0.125,0.150]],ground:[0.040,0.060,0.075],side:{d:[-0.15,-0.05,1.0],c:[0.34,0.41,0.44],w:0.70},light:function(){return DEEPL;}}""",7)
    s=re.sub(r'machines\.js\?v=\d+"','machines.js?v=7"',s)
    R("let phase='grid';","let DEEPL=0.9;   // how lit the moment is\nlet phase='grid';")
    i=s.index('<script src="../machines/machines.js?v=');s=s[:i]+'<script src="../machines/gentle.js?v=1"></script>\n'+s[i:];i=s.index('</script>',s.index('<script src="../machines/machines.js?v='))+9
    s=s[:i]+'\n<script src="../machines/sky.js?v=7"></script>\n<script src="../machines/neptune.js?v=1"></script>'+s[i:]
    s=worlds.arrive(s)
    ns={'R':R,'s':s}
    code='def f(R,box):\n'+shared;exec(code,ns);ns['f'](R,None)
    # ---- Neptune
    R("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS2=viewS;\n");R("function placeWorld(","let SKYS2=0;\nfunction placeWorld(")
    R("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONSKY){window.MOONSKY.begin('fathom',{scene:scene,renderer:renderer,stars:[],motes:[dust.material],light:function(){return 1;},busy:function(){return phase!=='grid'&&phase!=='done';}});
  const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS2,cam);};}}catch(e){}
try{if(window.MOONMACHINES)window.MOONMACHINES.stones('ice',{geos:astGeos,mat:astMat,live:function(){return asteroids.filter(function(a){return !a.gem;}).concat(astFree);}});}catch(e){}
try{if(window.MOONDEEP){
  const me=new THREE.Vector4(),KD={ship:0,pendulum:1,sail:2,trawler:3};
  window.MOONDEEP.begin({scene:scene,renderer:renderer,finish:FINISH,puffs:PUFFS,plain:[stars1,stars2,galaxy].concat(nebula?[nebula]:[],worldObjs.map(function(q){return q.mesh;}).filter(function(m){return !!m.geometry.parameters&&m.geometry.parameters.width===1600;})),ice:astMat,gem:gemMat,gemGeo:gemGeo,glints:glintAttr.array,
    busy:function(){return phase!=='grid'&&phase!=='done';},wind:function(s){return windAt(s,0,0,0).x;},eye:function(s){return [18*dsin(s*0.0011+WPH[6]),3+4*dsin(s*0.0017+WPH[7])];},spin:1,   // the storm turns the way the wind in it turns
    me:function(){const p=player||racers[sel];if(!p||!p.mesh)return null;const q=p.mesh.position;return me.set(q.x,q.y,q.z,phase==='grid'?1.6:(p.def.radius||1.4)*1.45);},kind:function(){return KD[(player||racers[sel]).def.key]||0;},roll:function(){const p=player||racers[sel];return p&&p.mesh?p.mesh.rotation.z:0;},
    dim:function(D,bolt){   // the machine stands in the same light as the sky, and then in its own
      const sl=D[10],lp=D[13],em=D[15];DEEPL=clamp(0.16+sl*0.84+lp*0.58+em*0.36+bolt*0.35,0.12,1.2);sun.position.set(-150,-85,1000);sun.color.setRGB(0.94,0.98,1.0);sun.intensity=1.25*sl+0.02+lp*0.10;ambientL.intensity=0.10+0.42*sl+0.10*lp;ambientL.color.setRGB(0.42,0.56,0.64);warmL.intensity=0.02+0.55*em;warmL.color.setRGB(0.80,0.24,0.10);
      const u=Math.min(1,0.10+sl*0.62+lp*0.75);iceMat.blending=THREE.AdditiveBlending;dust.material.color.setRGB(0.74*u,0.84*u,0.90*u);iceMat.color.setRGB(0.10+D[7]*0.9,0.12+D[8]*0.9,0.13+D[9]*0.9);glintMat.size=0.42;{const g=0.62+0.38*lp;glintMat.color.setRGB(0.90*g,0.95*g,g);}
      PUFFS.forEach(function(q){q.m.material.color.setRGB(D[4]*1.05+0.02*sl,D[5]*1.05+0.02*sl,D[6]*1.05+0.02*sl);});wstreaks.forEach(function(w){w.mesh.material.color.setRGB(D[7],D[8],D[9]);});}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONDEEP.frame(SKYS2,cam);};}}catch(e){}"""+s[j:]
    # ---- the ice in the air was a thin flat sheet, from when down was along. head first it drew a horizon. now it is all round you (same number of draws)
    R("a[i*3]=rand(-240,240);a[i*3+1]=rand(-5,10);a[i*3+2]=rand(-1500,20);","{const w=rand(0,6.2831853),d=250*Math.sqrt(rand(0.004,1));a[i*3]=d*Math.cos(w);a[i*3+1]=d*Math.sin(w);}a[i*3+2]=rand(-1500,20);")
    for q in('ia','ia2'):R(q+"[i*3]=vrand(-240,240);"+q+"[i*3+1]=vrand(-5,10);","{const w=vrand(0,6.2831853),d=250*Math.sqrt(vrand(0.004,1));"+q+"[i*3]=d*Math.cos(w);"+q+"[i*3+1]=d*Math.sin(w);}")
    # ---- the machine names its shadow. once for each machine, early on, and never again
    R('<div id="announce"></div>','<div id="announce"></div>\n<div id="ours" aria-live="polite"><b></b><span></span></div>')
    R("#announce.show{color:rgba(232,234,238,.85)}","""#announce.show{color:rgba(232,234,238,.85)}
#ours{position:fixed;top:23%;width:100%;text-align:center;pointer-events:none;opacity:0;transition:opacity 1.4s ease}
#ours.show{opacity:1}
#ours b{display:block;font-weight:500;font-size:9px;letter-spacing:.34em;color:rgba(232,234,238,.55);margin-bottom:8px}
#ours span{font-size:13.5px;letter-spacing:.06em;color:rgba(238,242,246,.94);text-shadow:0 0 14px rgba(3,8,12,.75)}
body.clipping #ours,body.cine #ours{display:none!important}""")
    R("  if(annT>2.6)annEl.classList.remove('show');\n  hudEl.classList.toggle('quiet'","""  if(annT>2.6)annEl.classList.remove('show');
  if(!WITNESSING&&!REPLAY)oursTick(p,dt);
  hudEl.classList.toggle('quiet'""")
    R("  driftT=0;driftK=0;driftOn=false;raceWentOn=false;hYaw=0;","  oursT=-1;try{$('ours').classList.remove('show');}catch(e){}\n  driftT=0;driftK=0;driftOn=false;raceWentOn=false;hYaw=0;")
    R("function machKey(k){","""// "That's us. Our shadow." said once by each machine, while there is one to see, and never again. words only: the sim never reads it
let oursT=-1;
function oursTick(p,dt){
  try{
    const el=$('ours'),k='moonline.fathom.shadow.'+p.def.key;
    if(oursT<0){
      if(oursT===-2||raceT<5||p.s<1750||p.s>4600||annEl.classList.contains('show')||!(window.MOONDEEP&&window.MOONDEEP.ready))return;
      let said=null;try{said=localStorage.getItem(k);}catch(e){}
      if(said){oursT=-2;return;}
      el.firstChild.textContent=p.def.name;el.lastChild.textContent='That\u2019s us. Our shadow.';el.classList.add('show');oursT=0;return;}
    oursT+=dt;
    if(oursT>5||p.s>6600){el.classList.remove('show');oursT=-2;try{localStorage.setItem(k,'1');}catch(e){}}
  }catch(e){}
}
function machKey(k){""")
    # ---- an easier start on a weak card (gentle.js)
    s=GENTLE(s)
    s=s.replace('sky.js?v=7','sky.js?v=3');s=atoms_page.go(s);s=s.replace('sky.js?v=3','sky.js?v=7')
    R("(!window.MOONVENUS||!!window.MOONVENUS.ready);}","(!window.MOONDEEP||!!window.MOONDEEP.ready);}")
    return s
def GENTLE(s):
    g=[("antialias:true","antialias:!window.MOONLITE"),("postRT.samples=4","postRT.samples=window.MOONLITE?2:4"),("Math.min(window.devicePixelRatio||1,2)","Math.min(window.devicePixelRatio||1,window.MOONLITE?1:2)")]
    for a,b in g:
        print('gentle',s.count(a),a);s=s.replace(a,b)
    return s
if __name__=='__main__':
    src=subprocess.run(['git','-C','/home/claude/moonline','show','2670493:fathom/index.html'],capture_output=True,text=True).stdout
    s=build(src);open('/home/claude/moonline/fathom/index.html','w').write(s);print('fathom',len(s))
    i=s.index('/*GAME*/');open('/tmp/g_fat.js','w').write(s[i:s.index('</script>',i)])
