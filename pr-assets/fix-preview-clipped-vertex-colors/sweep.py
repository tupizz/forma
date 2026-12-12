"""Cross a narrow camera clipping threshold with a fixed, vertex-coloured part."""
import argparse,subprocess,json
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('binary')
p.add_argument('stripe',type=Path)
p.add_argument('--check',action='store_true')
a=p.parse_args()
root=a.stripe.resolve()
base=root/'base'
dest=root/'sweep'
dest.mkdir(exist_ok=True)
cams=[]
# Millimetres along +Y relative to the part's front at y = 0.5 m.
offsets=[-100,-10,-1,-.60,-.51,-.49,-.40,0,1,10,100]
def count_red(path):
    data=np.asarray(Image.open(path).convert('RGB')).astype(int)[163:197,460:560]
    return int((data[:,:,0]>data[:,:,1]*1.6).sum())
stats=[]
for i,mm in enumerate(offsets):
    cam=json.loads((base/'frame.json').read_text())
    cam['eye'][1]=.5+mm/1000
    cam['target'][1]=cam['eye'][1]+5
    cams.append(cam)
    q=dest/f'{i:02}.json'
    q.write_text(json.dumps(cam)+'\n')
    row=dict(offset_mm=mm)
    for tag in ['paint','solid']:
        png=dest/f'{tag}-{i:02}.png'
        subprocess.run([a.binary,'render','--strict','--scene','--camera',str(q),'--out',str(png),tag+'-front.sculta'],cwd=base,check=True,capture_output=True)
        row[tag]=count_red(png)
    stats.append(row)
(dest/'path.json').write_text(json.dumps(cams,indent=2)+'\n')
(dest/'samples.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps(stats))
if a.check:
    assert all(x['solid']==x['paint']==3400 for x in stats),stats
