import bpy,json
from mathutils import Vector
# where each part gets hurt: a point outside, a direction to look in. snapped onto the made surface.
Q={
'vector':{'nose':[((.5,2,-3.4),(-.10,-1,0)),((-2,.6,-2.5),(1,-.15,0)),((1.5,1.5,-1.4),(-.75,-1,0))],
 'hull':[((1.6,2,.35),(-.62,-1,0)),((-1.8,2,1.7),(.75,-1,0)),((-.6,3,-.3),(.12,-1,0))],
 'wing':[((2.25,3,1.55),(0,-1,0)),((-1.6,3,2.0),(0,-1,0)),((-2.3,3,.75),(.05,-1,0))],
 'drive':[((.9,3,4.2),(-.42,-1,0)),((-3,1.4,3.9),(1,-.45,0)),((1.7,3,2.95),(.1,-1,0))]},
'pendulum':{'nose':[((.3,3,-3.0),(-.05,-1,0)),((2,.8,-2.8),(-1,-.2,0)),((-1,2,-2.6),(.6,-1,0))],
 'hull':[((.45,3,.12),(0,-1,0)),((-2.5,2.2,-.1),(1,-.85,0)),((.52,-.30,3),(0,0,-1))],
 'wing':[((1.2,3,1.4),(0,-1,0)),((-1.35,3,1.55),(0,-1,0)),((.75,3,1.25),(0,-1,0))],
 'drive':[((.80,.99,3),(0,0,-1)),((-1.0,.72,3),(0,0,-1)),((.1,.35,6),(0,0,-1))]},
'sail':{'nose':[((.2,3,-2.9),(0,-1,0)),((-2,.6,-2.2),(1,-.2,0)),((2,.7,-1.7),(-1,-.25,0))],
 'hull':[((.15,3,1.25),(0,-1,0)),((-2,.9,.2),(1,-.35,0)),((2,.8,2.0),(-1,-.3,0))],
 'drive':[((1.6,5,.44),(0,-1,0)),((-2.6,5,.44),(0,-1,0)),((-1.4,.52,5),(0,0,-1))]},
'trawler':{'nose':[((1.49,1.58,3),(0,0,-1)),((-2.02,.75,3),(0,0,-1)),((-.55,2.13,3),(0,0,-1))],
 'hull':[((.22,3,1.3),(0,-1,0)),((-2.5,1.4,1.3),(1,-.5,0)),((.1,3,-.25),(0,-1,0))],
 'wing':[((1.45,3,1.5),(0,-1,0)),((-1.6,3,1.9),(0,-1,0)),((-1.25,3,1.2),(0,-1,0))],
 'drive':[((.15,3,3.05),(0,-1,0)),((-2,.6,2.9),(1,-.25,0)),((.6,2,2.3),(-.35,-1,0))]}}
out={}
for f,P in Q.items():
    bpy.ops.wm.open_mainfile(filepath=f'/home/claude/vec/{f}.blend');ob=bpy.data.objects['VECTOR'];me=ob.data
    at=me.attributes.get('part');nm=(ob.get('parts') or 'body').split(',')
    k='ship' if f=='vector' else f;out[k]={}
    for p,L in P.items():
        r=[]
        for o,d in L:
            h,l,n,i=ob.ray_cast(Vector(o),Vector(d).normalized())
            pt=nm[at.data[i].value] if h and at else 'body'
            print(k,p,h,[round(x,2) for x in l],[round(x,2) for x in n],me.materials[me.polygons[i].material_index].name if h else '-',pt)
            r.append([round(x,3) for x in l]+[round(x,3) for x in n]+[pt])
        out[k][p]=r
json.dump(out,open('scarpos.json','w'))
