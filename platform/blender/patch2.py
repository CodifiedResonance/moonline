import sys,shutil
C=open('/home/claude/moonline/crescent/index.html').read()
def patch(s,rattle='0.32',cut="p.cut=2.5;p.burnT=0;p.charge=100;reactorCut();"):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
    rep('machines.js?v=1','machines.js?v=2')
    # css + card
    i=C.index('#gCrew{display:none');j=C.index('#btnPass{display:none')
    rep('#hudGhost{',C[i:j]+'@media (max-width:600px){#gCrew{font-size:9.5px;line-height:1.6}#gCrew .cl{display:none}}\n#hudGhost{')
    k=C.index('<div id="gCrew"></div>');assert '<div id="vHow"></div>' in s
    rep('        <div id="vHow"></div>\n','        <div id="vHow"></div>\n        <div id="gCrew"></div>\n')
    # the block
    a=C.index("const PARTS={ship:");b=C.index("const SCARPOS=");c=C.index("// ------------------------------------------------------------ grid ui",b)
    blk=C[a:c]
    def r2(x,y,n=1):
        nonlocal blk
        assert blk.count(x)==n,(blk.count(x),x[:80]);blk=blk.replace(x,y)
    r2("&&!HANDED_MACH&&!REPLAY&&!!player","&&!REPLAY&&!!player")
    r2("return !WITNESSING&&!COND_LOCKED&&","return !WITNESSING&&")
    r2("'moonline.e2.machine.'+k","'moonline.e1.machine.'+k")
    r2("return {p:s.p,w:s.w,st:st,en:at};","return {p:s.p,w:s.w,o:s.o||s.w,st:st,en:at};")
    r2("return {p:q.p,w:Math.round(q.w*f*100)/100};","return {p:q.p,w:Math.round(q.w*f*100)/100,o:q.o};")
    x=blk.index("let COND={s:[]");y=blk.index("const SCARPOS=")
    blk=blk[:x]+"""let CARRIED={s:[],rel:100};   // what it leaves the hangar with: [{p,w,o}], released at %
let RUNSCARS=[];              // what this crossing does to it: [part, hundredths]
function carriedNow(k){const n=machNow(k,Date.now());return {s:n.scars,rel:Math.round(n.mend*100)};}
function endScars(){          // what it comes home with: what it left with, and what this crossing did
  const m={};CARRIED.s.forEach(function(s){m[s.p]={p:s.p,w:s.w,o:s.o};});
  RUNSCARS.forEach(function(s){const w=s[1]/100,q=m[s[0]]||(m[s[0]]={p:s[0],w:0,o:0});q.w=Math.min(1,q.w+w);q.o=Math.min(1,Math.max(q.o,q.w));});
  return Object.keys(m).sort().map(function(k){return m[k];});
}
function showScars(mesh,key,list){try{(mesh.userData.scarM||[]).forEach(function(o){mesh.remove(o);});mesh.userData.scarM=[];
  if(window.MOONMACHINES&&window.MOONMACHINES.scars(mesh,list))return;   // the made ones carry their own damage
  scarMarks(mesh,key,list.map(function(s){return [s.p,Math.round(s.w*100)];}));}catch(e){}}
"""+blk[y:]
    x=blk.index("function addScar(");y=blk.index("function crewHTML(k){")
    blk=blk[:x]+"""function addScar(part,w){
  RUNSCARS.push([part,Math.max(1,Math.round(w*100))]);
  if(machLive()){try{saveMach(player.def.key,{v:1,landed:Date.now(),scars:endScars()});}catch(e){}}   // kept the moment it happens: leaving does not undo it
  if(player&&!WITNESSING)showScars(player.mesh,player.def.key,endScars().map(function(q){return {p:q.p,w:q.w,o:q.o,f:q.p===part};}));
}
"""+blk[y:]
    x=blk.index("  if(HANDED_MACH&&HANDED_MACH.k===k)");y=blk.index("  const now=Date.now(),n=machNow(k,now);if(!n.m)return '';")
    blk=blk[:x]+blk[y:]
    head="""// ------------------------------------------------------------ the machine remembers
// a hit leaves a scar, and the scar stays. a hangar crew mends it in real time: twelve hours, half; a day, whole.
// take it early and it flies with what they had not got to. here on the proving ground it shows and does not slow you:
// a line must re-run the same for everyone, so nothing below may ever touch the simulation.
const E2_DAY=24*3600*1000;
"""
    assert 'HANDED_MACH' not in blk and 'COND' not in blk and 'E2_DAY' in blk
    n=s.count("// ------------------------------------------------------------ grid ui")
    rep("// ------------------------------------------------------------ grid ui",head+blk+"// ------------------------------------------------------------ grid ui")
    rep("  bTop.style.width=Math.round(d.top/360*100)+'%';","""  try{const ch=crewHTML(d.key);$('gCrew').innerHTML=ch;$('gCrew').style.display=ch?'block':'none';
    $('btnLaunch').textContent=ch?'REQUEST EARLY RELEASE':'LAUNCH';}catch(e){}
  bTop.style.width=Math.round(d.top/360*100)+'%';""")
    rep("  phase='count';cdT=0;cdStep=-1;\n  try{$('btnRestart')","""  RUNSCARS=[];CARRIED=REPLAY?{s:[],rel:100}:carriedNow(player.def.key);
  if(machLive()&&CARRIED.s.length){saveMach(player.def.key,{v:1,landed:Date.now(),m0:CARRIED.rel/100,scars:CARRIED.s});   // out of the hangar: the crew's unfinished work waits for it
    annEl.textContent='released at '+CARRIED.rel+'%, at the pilot\\u2019s request';annEl.classList.add('show');annT=0;}
  if(!WITNESSING)showScars(player.mesh,player.def.key,CARRIED.s);
  phase='count';cdT=0;cdStep=-1;
  try{$('btnRestart')""")
    rep("  player.lastHit=raceT;player.rattle=%s;\n"%rattle,"""  player.lastHit=raceT;player.rattle=0.32;
  if(phase==='race'){const ax=o?Math.abs(o.x-player.x):0,ay=o?Math.abs(o.y-player.y):0,R=player.def.radius;
    addScar(ax>R*0.9?'wing':(ay>R*0.7?'hull':'nose'),0.05+0.15*sz);}
""".replace('rattle=0.32','rattle='+rattle))
    rep("  crash(1.3,0); burst(p.x,p.y,p.s);\n","  crash(1.3,0); burst(p.x,p.y,p.s);\n  addScar('hull',0.40);addScar('wing',0.24);   // it is very large\n")
    rep(cut,cut+"if(phase==='race')addScar('drive',0.12);")
    rep("    results.classList.add('arrive');\n","""    try{if(machLive()){const es=endScars(),nNew=RUNSCARS.length;   // home: the crew takes it from here
      if(es.length&&(nNew||!CARRIED.s.length)){saveMach(p.def.key,{v:1,landed:Date.now(),scars:es});
        resSub.innerHTML+='<div class="uLine">'+p.def.name+' took '+nNew+' scar'+(nNew>1?'s':'')+' \\u00b7 the crew has it now \\u00b7 whole in 24 hours</div>';}
      else if(es.length){const mn=machNow(p.def.key,Date.now()),lh=Math.max(1,Math.round(E2_DAY*(1-mn.mend)/3600000));
        resSub.innerHTML+='<div class="uLine">no new scars \\u00b7 the crew has it back \\u00b7 whole in '+lh+' hour'+(lh>1?'s':'')+'</div>';}
    }}catch(e){}
    results.classList.add('arrive');
""")
    rep("let phase='grid';\n","let phase='grid';\nsetTimeout(function(){racers.forEach(function(r){showScars(r.mesh,r.def.key,carriedNow(r.def.key).s);});},0);   // in the bay you see what it has been through\nsetInterval(function(){if(phase!=='grid')return;showVehicle();racers.forEach(function(r){const c=carriedNow(r.def.key).s;if(c.length||(r.mesh.userData.scarList||[]).length)showScars(r.mesh,r.def.key,c);});},20000);\n")
    rep("  confirm:confirmPick,","  confirm:confirmPick,scar:function(p,w){addScar(p,w);},crewSkip:function(h){VEHICLES.forEach(function(v){const m=loadMach(v.key);if(m){m.landed-=h*3600000;saveMach(v.key,m);}});showVehicle();racers.forEach(function(r){showScars(r.mesh,r.def.key,carriedNow(r.def.key).s);});},carried:function(k){return carriedNow(k);},crew:function(k){return crewHTML(k);},")
    return s
if __name__=='__main__':
    s=patch(open('/home/claude/moonline/crossing/index.html').read());open('site/crossing/index.html','w').write(s);shutil.copy('machines.js','site/machines/machines.js');print('ok',len(s))
