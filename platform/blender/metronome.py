# Metronome: the made machines with Edition II's own damage, and CP 1919
import worlds,subprocess,sys,os,re
import atoms_page
def build(src):
    s=src
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
    # everything Echo has that is not Venus, taken from Echo so the two cannot part company
    e=open('echo.py').read();i=e.index('    # ---- the machine shows its own damage');j=e.index('    # ---- Venus');shared=e[i:j]
    s=worlds.machines(s,"""{   // black sky, a thin grey sheet of ash all round, and one light, which is a star the size of a city. the star itself is the scene's own light
    dome:[[0.042,0.046,0.056],[0.110,0.118,0.134]],ground:[0.060,0.064,0.074],side:{d:[-0.86,0.10,0.10],c:[0.46,0.51,0.58],w:0.55},light:function(){return PULL;}}""",7)
    s=re.sub(r'machines\.js\?v=\d+"','machines.js?v=7"',s)
    R("let phase='grid';","let PULL=0.9;   // how lit the moment is\nlet phase='grid';")
    i=s.index('<script src="../machines/machines.js?v=');s=s[:i]+'<script src="../machines/gentle.js?v=1"></script>\n'+s[i:];i=s.index('</script>',s.index('<script src="../machines/machines.js?v='))+9
    s=s[:i]+'\n<script src="../machines/sky.js?v=8"></script>\n<script src="../machines/pulsar.js?v=1"></script>'+s[i:]
    s=worlds.arrive(s)
    ns={'R':R,'s':s}
    code='def f(R,box):\n'+shared;exec(code,ns);ns['f'](R,None)
    # ---- CP 1919
    R("  galaxy.rotation.z+=0.00004;\n","  galaxy.rotation.z+=0.00004;\n  SKYS2=viewS;\n");R("function placeWorld(","let SKYS2=0;\nfunction placeWorld(")
    R("new THREE.Mesh(astGeos[(Math.random()*3)|0],(astMat.clone?astMat.clone():astMat));","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],((astMat.clone&&!window.MOONBEAT)?astMat.clone():astMat));")
    # the two instruments disagreed: one said twenty kilometres a second, the other crossed a million kilometres in a minute. now both use the same kilometre
    R("Math.round(bo.r*42).toLocaleString","Math.round(bo.r*0.105).toLocaleString")
    a="window.MOONMACHINES.begin(";i=s.index(a);j=s.index("}catch(e){}",i)+len("}catch(e){}")
    s=s[:j]+"""
try{if(window.MOONSKY){window.MOONSKY.begin('metronome',{scene:scene,renderer:renderer,stars:[],motes:[dust.material],light:function(){return 1;},busy:function(){return phase!=='grid'&&phase!=='done';}});
  const f0=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f0.call(scene,r,sc,cam);window.MOONSKY.frame(SKYS2,cam);};}}catch(e){}
try{if(window.MOONMACHINES)window.MOONMACHINES.stones('slag',{geos:astGeos,mat:astMat,live:function(){return asteroids.concat(astFree);}});}catch(e){}
try{if(window.MOONBEAT){
  const me=new THREE.Vector3(),st=[PSR.x,PSR.y,PSR.s];
  window.MOONBEAT.begin({scene:scene,renderer:renderer,plain:[stars1,stars2,galaxy,psrCore].concat(scene.children.filter(function(c){return c.material===iceMat||(c.geometry&&c.geometry.parameters&&c.geometry.parameters.radius===15500);})),stone:astMat,grains:[dust.material,streakMat],
    busy:function(){return phase!=='grid'&&phase!=='done';},th:function(){return beamAngle(t);},star:function(){return st;},
    me:function(){const p=player||racers[sel];if(!p||!p.mesh)return null;const q=p.mesh.position;return me.set(q.x,q.y+0.6,q.z);},
    dim:function(E,P,D){   // the machine stands in the light of the star, wherever the star has got to
      const bay=phase==='grid';PULL=bay?0.95:clamp(0.72+E*0.46,0.7,1.3);sun.position.set(P.x,P.y+(bay?260:0),P.z);if(bay)sun.position.set(-520,300,-160);sun.color.setRGB(0.90,0.95,1.0);sun.intensity=bay?1.5:2.1*E;
      ambientL.intensity=0.34;ambientL.color.setRGB(0.40,0.44,0.52);warmL.intensity=0.05;const u=0.30+0.5*E;dust.material.color.setRGB(0.80*u,0.86*u,0.95*u);}});
  const f1=scene.onBeforeRender;scene.onBeforeRender=function(r,sc,cam){f1.call(scene,r,sc,cam);window.MOONBEAT.frame(SKYS2,cam);};}}catch(e){}"""+s[j:]
    # ---- two old flaws on a narrow screen: the name of the place was printed over the chart, and RESTART ran into SOUND OFF
    R("@media (max-width:600px){#chart{top:104px;bottom:auto;width:58vw}}","@media (max-width:600px){#chart{top:104px;bottom:auto;width:58vw}#announce{top:200px}#btnRestart{right:160px}}")
    R("#btnRestart{right:150px;display:none}","#btnRestart{right:184px;display:none}")
    # ---- an easier start on a weak card (gentle.js)
    s=GENTLE(s)
    s=s.replace('sky.js?v=8','sky.js?v=3');s=atoms_page.go(s);s=s.replace('sky.js?v=3','sky.js?v=8')
    R("(!window.MOONVENUS||!!window.MOONVENUS.ready);}","(!window.MOONBEAT||!!window.MOONBEAT.ready);}")
    return s
def GENTLE(s):
    g=[("antialias:true","antialias:!window.MOONLITE"),("postRT.samples=4","postRT.samples=window.MOONLITE?2:4"),("Math.min(window.devicePixelRatio||1,2)","Math.min(window.devicePixelRatio||1,window.MOONLITE?1:2)")]
    for a,b in g:
        print('gentle',s.count(a),a);s=s.replace(a,b)
    return s
if __name__=='__main__':
    src=subprocess.run(['git','-C','/home/claude/moonline','show','e65bb2b:metronome/index.html'],capture_output=True,text=True).stdout
    s=build(src);open('/home/claude/moonline/metronome/index.html','w').write(s);print('metronome',len(s))
    i=s.index('/*GAME*/');open('/tmp/g_met.js','w').write(s[i:s.index('</script>',i)])
