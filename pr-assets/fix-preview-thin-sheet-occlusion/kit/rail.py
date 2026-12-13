"""Two-box visibility oracle for a 50 by 30 pixel patch. Inputs in metres, Z up."""
import sys,subprocess,math,json
import numpy as np
from pathlib import Path
from PIL import Image
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=False)
wall='Right = box(0.14,10,2.7) | move(1.24,4,1.47) | mat("steel",color=(0.48,0.56,0.66))\n'
strip='Go = box(0.12,7.5,0.54) | move(1.1,4.25,1.5) | '
flat=strip+'mat("green",color=(0.02,1,0.04))\n'
vertex=strip+'vcolor(low=(0.02,1,0.04),high=(0.02,1,0.04),ao=0)\n'
# Intersect the camera ray for each pixel centre with both box faces perpendicular to X.
focal=180/math.tan(math.radians(27))
rays=[]
for py in range(165,195):
    for px in range(495,545):
        vx=(px+.5-320)/focal
        vz=(180-py-.5)/focal
        dist=1.04/vx
        rear=1.17/vx
        assert .5 < 2.5+dist < 8 and 1.23 < 1.5+vz*dist < 1.77
        assert -1 < 2.5+rear < 9 and .12 < 1.5+vz*rear < 2.82
        assert 0 < dist < rear
        rays.append(rear-dist)
print('Analytic rail hits',len(rays),'Y separation (m)',min(rays),max(rays))
cams={}
for d in [5,1,2,4,6,10,20,50,100,1000]:
    c=dict(eye=[0,2.5,1.5],target=[0,2.5+d,1.5],up=[0,0,1],width=640,height=360,fov_y_degrees=54)
    dest=out/f'camera-{d}.json'
    dest.write_text(json.dumps(c)+'\n')
    cams[d]=dest
results=[]
for name,code in [('alone',flat),('wall',wall+flat),('reversed',flat+wall),('vertex',wall+vertex),('steel',wall)]:
    src=out/(name+'.sculta')
    src.write_text(code)
    row={'case':name,'expected':0 if name=='steel' else len(rays),'samples':{}}
    for d,cam in cams.items():
        png=out/f'{name}-{d}.png'
        subprocess.run([sys.argv[1],'render','--scene','--strict','--camera',cam,'--out',png,src],capture_output=True,check=True,cwd=out)
        patch=np.asarray(Image.open(png).convert('RGB'))[165:195,495:545]
        row['samples'][d]=int((patch[:,:,1]>patch[:,:,0]*1.6).sum())
    results.append(row)
    print(name,row['samples'])
(out/'counts.json').write_text(json.dumps(results,indent=2)+'\n')
if '--check' in sys.argv:
    assert all(s==r['expected'] for r in results for s in r['samples'].values()),'Unexpected pixels in rail region'
