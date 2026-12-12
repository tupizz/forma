"""Independent world-space oracle. Keep every child fixed while changing each pivot in Blender."""
from pathlib import Path
import struct
helpers=Path('verify.py').read_text().split("for name,src,g,part in")[0]
def rehinge(objects):
    for name,target in [('Frame',(.2,.1,1.1)),('Left',(-.52,-.38,1.05))]:
        o=objects[name]
        children=[(child,child.matrix_world.copy()) for child in o.children]
        m=o.matrix_world.copy()
        m.translation=target
        o.matrix_world=m
        b.context.view_layer.update()
        for child,w in children:
            child.matrix_world=w
        b.context.view_layer.update()
exec(helpers.replace('    frames={','    if edit:rehinge(objects)\n    frames={').replace("    g=objects['Left']","    if source:rehinge(objects)\n    g=objects['Left']"))
def delta(m,n):
    return max(abs(x-y) for r,t in zip(m,n) for x,y in zip(r,t))
def doc(path):
    d=Path(path).read_bytes()
    return json.loads(d[20:20+struct.unpack_from('<I',d,12)[0]])
for turn in ['Left','Frame']:
    parents,frames,ref=sample('cabinet.glb',turn,'HandleLeft')
    metrics[turn]={'parents':parents,'expected':{k:[list(r) for r in m] for k,m in frames.items()}}
    # Also check the direct world-axis formula without using Blender parenting.
    origin=frames[turn].translation
    for axis in 'XYZ':
        rotation=Matrix.Rotation(math.pi/2,3,frames[turn].to_3x3().col['XYZ'.index(axis)])
        for name,vs in ref['rest'].items():
            path=parents[name]
            while path and path!=turn:path=parents[path]
            expected=[origin+rotation@(v-origin) for v in vs] if path else vs
            assert distance(expected,ref[axis][name])<tol
    for name in ['point','cabinet-edit','mixed','mixed-second','mixed-mm','empty','shared','world']:
        file=out/(name+'.glb')
        links,actual,states=sample(file,turn)
        if name=='shared':
            assert links.pop('A')=='Left' and links.pop('B')=='Right'
            d=doc(file)
            assert len({n['mesh'] for n in d['nodes'] if n['name'] in ('A','B')})==1
            for part,pos in [('A',(1,2,3)),('B',(3,2,1))]:
                vs=states['rest'][part]
                assert (sum(vs,Vector())/len(vs)-Vector(pos)).length<tol
                for key,v in states.items():
                    points=v.pop(part)
                    if turn=='Left' and part=='B':assert distance(vs,points)<tol
                    elif key!='rest':
                        angle,axis=(-65,'Z') if key=='open' else (90,key)
                        rot=Matrix.Rotation(math.radians(angle),3,frames[turn].to_3x3().col['XYZ'.index(axis)])
                        assert distance(points,[origin+rot@(p-origin) for p in vs])<tol
        assert links==parents
        errors={k:compare(ref[k],states[k]) for k in ref}
        maximum={k:max(v.values()) for k,v in errors.items()}
        group_err={g:delta(frames[g],actual[g]) for g in frames}
        metrics[turn][name]=dict(max_m=maximum,errors=errors,frames=group_err,actual={k:[list(r) for r in m] for k,m in actual.items()})
        print(turn,name,maximum,flush=True)
        assert maximum['rest']<tol
        if name in ['point','cabinet-edit']:
            assert max(maximum.values())>.02
        elif name=='world':
            assert actual['Left'].translation.length<tol
        else:
            assert max(maximum.values())<tol and max(group_err.values())<tol
if not os.getenv('MEASURE_ONLY'):
    render('cabinet.glb','target',True)
    for name in ['point','cabinet-edit','mixed-second']:
        render(out/(name+'.glb'),name)
(out/'mixed.json').write_text(json.dumps(metrics,indent=2))
print('PASS mixed origins and bases')
