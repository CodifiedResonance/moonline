import os,shutil
s=open('/home/claude/moonline/crossing/index.html').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
rep('<script>/*GAME*/','<script src="../machines/machines.js?v=1"></script>\n<script>/*GAME*/')
for k in('Ship','Pendulum','Caravel','Trawler'):
    key={'Ship':'ship','Pendulum':'pendulum','Caravel':'sail','Trawler':'trawler'}[k]
    rep(f'build:build{k}}}',f"build:made(build{k},'{key}')}}")
rep('const VEHICLES=[\n',"""// the plain machine is always there first; the made one takes its place when it arrives (machines/machines.js)
function made(plain,key){return function(){const g=plain();try{if(window.MOONMACHINES)window.MOONMACHINES.fit(key,g);}catch(e){}return g;};}
const VEHICLES=[
""")
rep('    ghostMesh=def.build();\n','    ghostMesh=def.build();ghostMesh.userData.plain=true;   // a ghost keeps its plain shape: it is a memory, not a machine\n')
rep('  if(u.afterL)u.afterL.intensity','  if(u.cool)u.cool(h,inK);\n  if(u.afterL)u.afterL.intensity')
rep("let phase='grid';","let phase='grid';\ntry{if(window.MOONMACHINES)window.MOONMACHINES.begin(renderer,function(){return phase!=='grid'&&phase!=='done';});}catch(e){}")
os.makedirs('/home/claude/vec/site/crossing',exist_ok=True)
open('/home/claude/vec/site/crossing/index.html','w').write(s);shutil.copy('machines.js','site/machines/machines.js')
print('patched')
