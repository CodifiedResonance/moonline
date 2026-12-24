# the machines come out of atoms, on every platform that has the made ones
import sys
def go(s):
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
    a='<script src="../machines/sky.js?v=3"></script>';R(a,a+'\n<script src="../machines/atoms.js?v=1"></script>')
    R("function updateGrid(dt){\n  for(let i=0;i<racers.length;i++){\n","""// the machines do not arrive. they become certain (machines/atoms.js)
let ATOMS=0;
function atomsUp(){ATOMS=1;try{if(!window.MOONATOMS||!window.MOONMACHINES)return;
  window.MOONATOMS.begin({scene:scene,renderer:renderer,count:racers.length,sel:function(){return sel;},mesh:function(i){return racers[i]&&racers[i].mesh;},busy:function(){return phase!=='grid';},motes:function(){return BAY.objs.map(function(o){return o&&o.pts.material;});}});
  if(!window.MOONATOMS.ready)return;ATOMS=2;
  const f=scene.onBeforeRender;scene.onBeforeRender=function(r,s,c){f.call(scene,r,s,c);try{window.MOONATOMS.frame(c);}catch(e){}};}catch(e){}}
function updateGrid(dt){
  if(!ATOMS)atomsUp();
  for(let i=0;i<racers.length;i++){
    if(ATOMS===2){BAY.slide[i]=0;racers[i].x=0;racers[i].y=dsin(t*1.1)*0.18;racers[i].mesh.visible=window.MOONATOMS.sees(i);continue;}
""")
    R("  setEngine(({ship:0.13,pendulum:0.03,sail:0,trawler:0.09})[VEHICLES[sel].key]||0.06,false,false);","  setEngine((({ship:0.13,pendulum:0.03,sail:0,trawler:0.09})[VEHICLES[sel].key]||0.06)*(ATOMS===2?window.MOONATOMS.lit():1),false,false);")
    # nobody leaves before the machine and its world are here. it forms on into the countdown.
    R("mesh:function(i){return racers[i]&&racers[i].mesh;}","mesh:function(i){return M[i];}")
    R("  window.MOONATOMS.begin({scene:scene","  const M=racers.map(function(r){return r.mesh;});\n  window.MOONATOMS.begin({scene:scene")
    R("busy:function(){return phase!=='grid';},motes","busy:function(){return phase!=='grid'&&phase!=='count';},hurry:function(){return phase==='count'?1.35:1;},motes")
    R("function confirmPick(){\n","""const OPENED=performance.now();let LETTING=false;
function allHere(){   // the machine you chose, and the place
  const m=racers[sel]&&racers[sel].mesh;if(!window.MOONMACHINES||!m||performance.now()-OPENED>9500)return true;
  return !!m.userData.made&&!!window.MOONMACHINES.stonesReady&&(!window.MOONSKY||!!window.MOONSKY.ready)&&(!window.MOONDECK||!!window.MOONDECK.ready)&&(!window.MOONVENUS||!!window.MOONVENUS.ready);}
function whenHere(){return new Promise(function(ok){const t0=performance.now();(function look(){if(allHere()||performance.now()-t0>5000)ok();else setTimeout(look,50);})();});}
function letGo(){if(phase!=='grid'||LETTING)return;if(allHere()){confirmPick();return;}LETTING=true;$('btnLaunch').style.opacity='.45';
  whenHere().then(function(){LETTING=false;$('btnLaunch').style.opacity='';confirmPick();});}
function confirmPick(){
""")
    R("{e.preventDefault();confirmPick();}","{e.preventDefault();letGo();}")
    R("if(edge('a',B(0))){initAudio();confirmPick();}","if(edge('a',B(0))){initAudio();letGo();}")
    R("$('btnLaunch').addEventListener('click',function(){initAudio();confirmPick();});","$('btnLaunch').addEventListener('click',function(){initAudio();letGo();});")
    R("renderer.domElement.style.cursor='';confirmPick();}});","renderer.domElement.style.cursor='';letGo();}});")
    R("sel=i;showVehicle();BAY.slide[sel]=0;confirmPick();","sel=i;showVehicle();BAY.slide[sel]=0;letGo();")
    R("function clipFilm(){","async function clipFilm(){")
    R("  confirmPick();for(let g=0;g<8&&phase==='count';g++)updateCount(0.9);\n  CLIP.segI","  await whenHere();     // the film is of the machine you flew\n  confirmPick();for(let g=0;g<8&&phase==='count';g++)updateCount(0.9);\n  CLIP.segI")
    return s
if __name__=='__main__':
    root=sys.argv[1]
    for w in sys.argv[2].split(','):
        p=f'{root}/{w}/index.html';s=open(p).read()
        open(p,'w').write(go(s));print(w)
