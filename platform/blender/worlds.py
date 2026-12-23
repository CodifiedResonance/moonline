import sys
import patch2
def machines(s,world,ver):
    src=open('/home/claude/vec/patch.py').read();i=src.index("def rep(");j=src.index("os.makedirs('/home")
    ns={'s':s};exec(src[i:j],ns);s=ns['s']
    a="return phase!=='grid'&&phase!=='done';})"
    assert s.count(a)==1;return s.replace(a,a[:-1]+(','+world if world else '')+')')
class Opt:pass
def scars(s,skip=()):
    # patch2 anchors that a world may not have
    fake={'visitor':"  crash(1.3,0); burst(p.x,p.y,p.s);\n"}
    add=''
    for k in skip: s+=fake[k]; add+=fake[k]
    s=patch2.patch(s)
    for k in skip:
        i=s.rindex(fake[k].rstrip('\n'));s=s[:i].rstrip('\n')+'\n'
    return s
STONES={'crossing':'rock','ringfall':'ice'}
def stones(name,s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
    rep("new THREE.Mesh(astGeos[(Math.random()*3)|0],astMat);\n","new THREE.Mesh(astGeos[(Math.random()*astGeos.length)|0],astMat);m.rotation.set(Math.random()*6.28,Math.random()*6.28,Math.random()*6.28);\n")
    a="window.MOONMACHINES.begin("
    i=s.index(a);j=s.index("}catch(e){}",i);s=s[:j]+"if(window.MOONMACHINES)window.MOONMACHINES.stones('%s',{geos:astGeos,mat:astMat,live:function(){return asteroids.concat(astFree);}});"%STONES[name]+s[j:]
    return s
W={
'ringfall':dict(skip=('visitor',),world="""{   // Saturn's light: the ring below throws it up at you, the planet stands to port, and in its shadow there is almost none
    ground:[0.40,0.355,0.275],side:{d:[-0.55,-0.10,-0.83],c:[0.30,0.26,0.19],w:0.80},bright:1,light:function(){return lightLevel;}}"""),
}
def world(name,s,ver):
    c=W[name];s=scars(machines(s,c['world'],ver),c['skip'])
    s=stones(name,s)
    return s.replace('machines.js?v=2','machines.js?v=%d'%ver)
if __name__=='__main__':
    import os,shutil
    if sys.argv[1]=='crossing':
        s=open('/home/claude/moonline/crossing/index.html').read();s=stones('crossing',s).replace('machines.js?v=2','machines.js?v=3');open('site/crossing/index.html','w').write(s);shutil.copy('machines.js','site/machines/machines.js');print('crossing',len(s));sys.exit()
    n=sys.argv[1];os.makedirs('site/'+n,exist_ok=True)
    s=world(n,open('/home/claude/moonline/%s/index.html'%n).read(),3);open('site/%s/index.html'%n,'w').write(s);shutil.copy('machines.js','site/machines/machines.js')
    i=s.index('/*GAME*/');open('/tmp/g.js','w').write(s[i:s.index('</script>',i)]);print(n,len(s))
