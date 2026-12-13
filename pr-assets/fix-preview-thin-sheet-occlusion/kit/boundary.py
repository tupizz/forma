"""Independent pinhole ray to box intersections. Every archive object is an unrotated box."""
import itertools,json,re
from pathlib import Path
import numpy as np
from PIL import Image
root=Path('inputs/archive')
boxes=[]
for line in (root/'scene.sculta').read_text().splitlines()[1:]:
    name,sd,sc=re.match(r'(\w+) = box\(([^)]+)\) \| move\(([^)]+)\)',line).groups()
    c=np.fromstring(sc,sep=',')
    h=np.fromstring(sd,sep=',')/2
    boxes.append((name,c-h,c+h))
print(len(boxes),'boxes')
def unit(v):return v/np.linalg.norm(v)
def frame(tag):
    cam=json.loads((root/(tag+'.json')).read_text())
    eye=np.array(cam['eye'])
    f=unit(cam['target']-eye)
    r=unit(np.cross(f,cam['up']))
    u=unit(np.cross(r,f))
    h,w=cam['height'],cam['width']
    k=.5*h/np.tan(np.deg2rad(cam['fov_y_degrees']/2))
    y,x=np.indices((h,w))
    ray=f[:,None,None]+(r[:,None,None]*(x+.5-w/2)-u[:,None,None]*(y+.5-h/2))/k
    inv=1/np.where(ray==0,1e-30,ray)
    depth=np.full((h,w),np.inf)
    hit=np.full((h,w),-1)
    for i,(name,lo,hi) in enumerate(boxes):
        v=np.array(list(itertools.product(*zip(lo,hi))))-eye
        d=v@f
        if d.max()<=0:continue
        region=np.s_[:,:]
        if d.min()>0:
            px=w/2+k*(v@r)/d
            py=h/2-k*(v@u)/d
            l,t=max(0,int(px.min())-1),max(0,int(py.min())-1)
            a,b=min(w,int(px.max())+2),min(h,int(py.max())+2)
            if l>=a or t>=b:continue
            region=np.s_[t:b,l:a]
        q=inv[:,region[0],region[1]]
        a=(lo-eye)[:,None,None]*q
        b=(hi-eye)[:,None,None]*q
        lower=np.minimum(a,b)
        enter=lower.max(0)
        leave=np.maximum(a,b).min(0)
        ok=(enter>0)&(enter<=leave)&(enter<depth[region])
        depth[region][ok]=enter[ok]
        hit[region][ok]=i*3+lower.argmax(0)[ok]
    stripe=np.isin(hit//3,[1,2])
    interior=stripe.copy()
    for dy,dx in itertools.product(range(-1,2),repeat=2):
        interior &= hit==np.roll(hit,(dy,dx),axis=(0,1))
    interior[:2]=interior[-2:]=False
    interior[:,:2]=interior[:,-2:]=False
    result=[tag,int(stripe.sum()),int(interior.sum())]
    first=None
    for label in labels:
        a=np.asarray(Image.open(Path(label,'archive',tag+'.png')).convert('RGB'))
        orange=a[:,:,0]>1.5*a[:,:,1]
        result.extend([int((orange&stripe).sum()),int((orange&interior).sum())])
        if first is None:first=orange
        elif label==labels[1]:
            lost=stripe&first&~orange
            gained=stripe&~first&orange
            print('delta',tag,int(lost.sum()),int(gained.sum()),int((interior&lost).sum()),
                  int(np.sum((first&stripe).any(1)&~(orange&stripe).any(1))),int(lost.sum(axis=1).max()),
                  sum(int(np.sum((first&(hit//3==part)).any(1)&~(orange&(hit//3==part)).any(1))) for part in [1,2]))
            assert not (interior&lost).any()
    print(*result,flush=True)
    return result[1:]
import sys
labels=sys.argv[1:]
print('delta = lost, gained, lost interior, rows losing both stripes, maximum loss per row, single-stripe rows lost. All rays and interiors, then orange per renderer',labels)
print('totals',np.sum([frame(f'f{i:02}') for i in range(24)],axis=0))
