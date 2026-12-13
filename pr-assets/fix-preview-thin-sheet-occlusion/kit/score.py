"""Score real outputs. Check hidden geometry, visible controls and independent references."""
import sys,json,hashlib,re
from pathlib import Path
from PIL import Image
import numpy as np
p=Path(sys.argv[1]).resolve()
def read(path): return json.loads((p/path).read_text())
def rgb(path):
    with Image.open(p/path) as im:return np.asarray(im.convert('RGB'))
def change(a,b):
    return int(np.any(rgb(a)!=rgb(b),axis=2).sum())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def by_scene(tag):
    folder=p/('cab-'+tag)
    rows={}
    for line in (p/('cab-'+tag+'.log')).read_text().splitlines():
        name,number,_,_,_,blocked,*rest=line.split()
        d=change(folder/name/'control.png',folder/name/'test.png')
        assert d==int(number)
        rows[name]=dict(blocked=blocked=='True',pixels=d)
    neg=[c['pixels'] for c in rows.values() if c['blocked']]
    pos=[c['pixels'] for c in rows.values() if not c['blocked']]
    assert len(neg)==39 and len(pos)==9 and min(pos)>0
    if tag!='base':assert sum(neg)==0
    return dict(hidden=len(neg),leaks=sum(i!=0 for i in neg),pixels=sum(neg),positive=len(pos),cases=rows)
tags=['base','fixed']+(['joint'] if (p/'cab-joint').exists() else [])
out={}
motion=read('motion/metrics.json')
rays=read('motion/blender-rays.json')
assert len(rays)==54 and all(r['expected']==r['visible'] for r in rays.values())
assert read('red/counts.json')['original']>0 and not any(read('green/counts.json').values())
for tag in tags:
    candidate=tag!='base'
    k='patch' if tag=='fixed' else tag
    data=out[tag]=dict(cabinet=by_scene(tag))
    slides=[r for r in motion.values() if 'exposed' in r]
    hidden=[r[k]['rows'] for r in slides if not r['exposed']]
    open_=[r[k]['rows'] for r in slides if r['exposed']]
    assert len(hidden)==19 and len(open_)==23
    data['shutter']=dict(covered=sum(v==0 for v in hidden),exposed=sum(v>=90 for v in open_),rows=sum(open_))
    if candidate:
        assert max(hidden)==0 and min(open_)>=90
        for key,r in motion.items():
            if 'exposed' not in r:
                assert (r[k]['total']==0 if key.endswith('covered') else r[k]['rows']>=90),key
    d=[v[k] for v in read('diagonal/data.json').values()]
    data['diagonal']=dict(total=len(d),leaks=sum(v>0 for v in d),pixels=sum(d))
    assert len(d)==48 and (not candidate or sum(d)==0)
    limits=(p/('limits-'+tag+'.log')).read_text().splitlines()
    rows=[int(i.split()[-1]) for i in limits]
    data['folds'],data['slots']=rows[:6],rows[6:]
    bars=(p/('adverse-'+tag+'.log')).read_text().splitlines()
    data['bars']=[int(v.split()[2]) for v in bars[::2]]
    data['barSlot']=[int(v.split()[-1]) for v in bars[1::2]]
    seam=(p/('seams-'+tag+'.log')).read_text().splitlines()
    data['seamRows']=[int(line.split()[7]) for line in seam[:6]]
    if candidate:
        assert data['folds']==[160]*6 and len(rows)==10 and min(rows[6:])>=110
        assert data['bars']==[0]*5 and min(data['barSlot'])>=35
        assert data['seamRows']==[40]*6
        assert '40}' in (p/('tie-'+tag+'.log')).read_text()
    m=read('controls-'+tag+'/metrics.json')
    assert m['partial']['left']==0 and m['partial']['right']>5000
    for name,r in m.items():
        if name in ('flush','proud','partial','seam'):assert r['changed']>0
        else:assert r['changed']==0,(tag,name,r)
    matrix=read(tag+'-matrix/rows.json')
    data['rail']=[len(matrix),sum(i[-2] for i in matrix),sum(i[-1] for i in matrix)]
    assert data['rail'][-1]==0
    names={}
    for scene in ['archive','orrery']:
        for file in (p/('controls-'+tag)/scene).glob('*.png'):
            ref=p/'controls-base'/scene/file.name
            if file.stem in ('iso','top','quad'):assert sha(file)==sha(ref)
            names[scene+'/'+file.stem]=change(file,ref)
    data['changes']=names
    print(tag,'cabinet',*[data['cabinet'][key] for key in ('hidden','leaks','pixels','positive')])
    print(tag,{key:val for key,val in data.items() if key!='cabinet'})
if 'joint' in tags:
    # Only compare like-for-like preview pixels. Exclude derived difference masks.
    pairs=[]
    for prefix in ('cab','controls','limits','fold','slot','bars','tie'):
        for f in (p/(prefix+'-fixed')).rglob('*.png'):
            if f.stem=='delta':continue
            name=f.relative_to(p/(prefix+'-fixed'))
            tmpl=re.sub('^fixed(?=-|\\.)','*',str(name))
            other=list((p/(prefix+'-joint')).glob(tmpl))
            assert len(other)==1,(f,other)
            pairs.append((f,other[0]))
    for f in (p/'motion').glob('*/patch-*.png'):pairs.append((f,f.with_name(f.name.replace('patch-','joint-'))))
    for f in (p/'diagonal').glob('*/patch*.png'):pairs.append((f,f.with_name(f.name.replace('patch','joint'))))
    for f in (p/'fixed/archive').glob('*.png'):pairs.append((f,p/'joint/archive'/f.name))
    for a,b in pairs:assert sha(a)==sha(b),(a,b)
    out['integrationPairs']=len(pairs)
    print('byte-identical with compact branch',len(pairs))
out['cycles']={}
for key in ('front','yaw30','yaw60','open0','open30'):
    n=change('blender/'+key+'-control.png','blender/'+key+'-test.png')
    assert n>12000 if key.startswith('open') else n==0
    out['cycles'][key]=n
print('Cycles',out['cycles'])
stress=[list(map(float,l.split()[5:])) for l in (p/'stress.log').read_text().splitlines() if l.startswith('target gap base fix ')]
assert len(stress)==28 and sum(row[-1] for row in stress)==0
out['stress']=[len(stress),sum(row[-2]>0 for row in stress),sum(row[-1]>0 for row in stress)]
print('stress N, before, after',out['stress'])
(p/'score.json').write_text(json.dumps(out,indent=2)+'\n')
