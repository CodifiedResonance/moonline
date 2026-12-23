# Echo: the made machines with Edition II's own damage, and Venus
import worlds,re,shutil,sys,subprocess
def build(src):
    s=src
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
    # ---- machines
    s=worlds.machines(s,"""{   // no sun. a sky that is the same all round, orange, and a ground that gives some of it back
    dome:[[0.62,0.34,0.15],[0.30,0.135,0.050]],ground:[0.085,0.042,0.020],light:function(){return ECHOL;}}""",6)
    R('machines.js?v=1"','machines.js?v=6"')
    R("let phase='grid';","let ECHOL=0.9;   // how lit the moment is\nlet phase='grid';")
    i=s.index('<script src="../machines/machines.js?v=');i=s.index('</script>',i)+9
    s=s[:i]+'\n<script src="../machines/sky.js?v=2"></script>\n<script src="../machines/venus.js?v=1"></script>'+s[i:]
    s=worlds.arrive(s)
    # ---- the machine shows its own damage. what the damage does to you is untouched
    R("w:s.w,st:st,en:at};","w:s.w,o:s.o||s.w,st:st,en:at};")
    R("w:Math.round(q.w*f*100)/100};","w:Math.round(q.w*f*100)/100,o:q.o};")
    R("let releaseNote=null;","let releaseNote=null;\nlet WORST={},FRESH='';      // how bad each scar was when it happened, so that a mended one still shows where it was: drawn only\nfunction asWas(k){const m=loadMach(k),q={};if(m)m.scars.forEach(function(s){q[s.p]=s.o||s.w;});return q;}\nfunction kept(p,w){return {p:p,w:w,o:Math.min(1,Math.max(w,WORST[p]||0))};}")
    R("function scarMarks(mesh,key,list){   // you see it: scorches, and a crack still glowing where it is fresh\n  if(!mesh)return;\n  (mesh.userData.scarM||[]).forEach(function(o){mesh.remove(o);});mesh.userData.scarM=[];\n",
"""function scarMarks(mesh,key,list,was){   // you see it: scorches, and a crack still glowing where it is fresh
  if(!mesh)return;
  (mesh.userData.scarM||[]).forEach(function(o){mesh.remove(o);});mesh.userData.scarM=[];
  if(window.MOONMACHINES){const by={},O=was||WORST;list.forEach(function(s){by[s[0]]=Math.min(100,(by[s[0]]||0)+s[1]);});   // the made ones carry their own damage
    if(window.MOONMACHINES.scars(mesh,Object.keys(by).sort().map(function(p){const w=by[p]/100;return {p:p,w:w,o:Math.min(1,Math.max(w,O[p]||0)),f:p===FRESH};})))return;}
""")
    R("{return {p:s[0],w:s[1]/100};}","{return kept(s[0],s[1]/100);}",3)
    R("try{scarMarks(player.mesh,player.def.key,COND.s.concat(RUNSCARS));}catch(e){}","FRESH=part;try{scarMarks(player.mesh,player.def.key,COND.s.concat(RUNSCARS));}catch(e){}FRESH='';")
    R("  if(!COND_LOCKED)COND=HANDED_MACH?HANDED_MACH.cond:condFromNow(player.def.key);\n","  if(!COND_LOCKED)COND=HANDED_MACH?HANDED_MACH.cond:condFromNow(player.def.key);\n  WORST=(COND_LOCKED||HANDED_MACH)?{}:asWas(player.def.key);\n")
    a="setTimeout(function(){try{racers.forEach(function(r){scarMarks(r.mesh,r.def.key,(HANDED_MACH&&HANDED_MACH.k===r.def.key)?HANDED_MACH.cond.s:condFromNow(r.def.key).s);});}catch(e){}},0);"
    R(a,"""function bayScars(){try{racers.forEach(function(r){const h=HANDED_MACH&&HANDED_MACH.k===r.def.key;scarMarks(r.mesh,r.def.key,h?HANDED_MACH.cond.s:condFromNow(r.def.key).s,h?{}:asWas(r.def.key));});}catch(e){}}
setTimeout(bayScars,0);setInterval(function(){if(phase!=='grid')return;showVehicle();bayScars();},20000);   // the crew is working while you look""")
    # ---- struck
    a="  if(phase==='race'){\n    cargo=Math.max(0,cargo-(2.5+5*sz));"
    R(a,"  if(window.MOONSKY&&o)window.MOONSKY.strike((player.x+o.x)/2,(player.y+o.y)/2,player.s+3,player.x>=o.x?1:-1,sz,player.speed);\n"+a)
    # ---- Venus
    R("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS2=viewS;\n");R("function placeWorld(","let SKYS2=0;\nfunction placeWorld(")
    R("RD.sw=(RD.sw+0.011)%1;","RD.sw=(window.MOONVENUS&&window.MOONVENUS.ready)?window.MOONVENUS.sweep():(RD.sw+0.011)%1;")   # the strip and the ground hear the same echo
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONSKY){window.MOONSKY.begin('echo',{scene:scene,renderer:renderer,stars:[],motes:[dust.material],light:function(){return 1;},busy:function(){return phase!=='grid'&&phase!=='done';}});
  const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS2,cam);};}}catch(e){}
try{if(window.MOONMACHINES)window.MOONMACHINES.stones('lava',{geos:astGeos,mat:astMat,live:function(){return asteroids.concat(astFree);}});}catch(e){}
try{if(window.MOONVENUS){
  const FIRE={ship:[1.0,0.52,0.20],pendulum:[0.16,0.62,0.56],sail:[0.34,0.32,0.28],trawler:[0.85,0.40,0.14]},fr=[0,0,0,0,0,0];
  window.MOONVENUS.begin({scene:scene,renderer:renderer,finish:FINISH,floor:FLOOR,rim:RIM,centre:canyonC,width:canyonW,plain:[wallL,wallR,floorM],motes:[iceMat,dust.material],stone:astMat,
    busy:function(){return phase!=='grid'&&phase!=='done';},
    dim:function(k){ECHOL=k;const d=0.30+0.70*Math.min(1,k);dust.material.color.setRGB(0.91*d,0.66*d,0.44*d);iceMat.color.setRGB(0.80*d,0.52*d,0.28*d);},
    fire:function(){   // the ground under you is lit by what you are burning
      const p=player||racers[sel];if(!p||!p.mesh)return null;const c=FIRE[p.def.key]||FIRE.ship,b=phase==='grid'?0.5:(phase==='done'?Math.max(0,1-doneT/1.4)*0.6:0.75+(playerBoosting?0.85:0));
      const q=p.mesh.position;fr[0]=q.x;fr[1]=q.y;fr[2]=q.z+6.5;const g=b*2.3*(0.93+0.07*Math.sin(t*41.0)*Math.sin(t*23.0));fr[3]=c[0]*g;fr[4]=c[1]*g;fr[5]=c[2]*g;return fr;}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONVENUS.frame(SKYS2,cam);};}}catch(e){}"""+s[j:]
    # the night side, on the card at the end
    R(" \\u00b7 about 465\\u00b0C at about 92 bar'"," \\u00b7 about 465\\u00b0C at about 92 bar, hot enough that the ground glows faintly at night: Parker Solar Probe photographed it in 2020 and 2021'")
    return s
if __name__=='__main__':
    import os
    os.makedirs('site/echo',exist_ok=True);s=build(subprocess.run(['git','-C','/home/claude/moonline','show','50e403e:echo/index.html'],capture_output=True,text=True).stdout);open('site/echo/index.html','w').write(s);print('echo',len(s))
    i=s.index('/*GAME*/');open('/tmp/g_echo.js','w').write(s[i:s.index('</script>',i)])
    for f in('machines.js','deck.js','sky.js','venus.js'):shutil.copy(f,'site/machines/'+f)
