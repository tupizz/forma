from pathlib import Path
from PIL import Image
import numpy as np, sys, subprocess,json
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
cam=Path(__file__).resolve().parent/'originals'/'cam.json'
door='Door=box(8,0.001,5) | move(0,4.9005,0)\n'
module='Module=box(0.6,0.08,1.4) | move(0.3,4.951,0)\n'
post='Post=box(0.4,0.4,0.4) | move(30,0,0)\n'
back='Back=box(8,0.1,5) | move(0,6,0)\n'
counts={}
for label,extra in [('original',post+back),('no-back',post),('no-post',back),('minimal','')]:
    imgs=[]
    for role,obj in [('control',''),('test',module)]:
        f=out/(label+'-'+role)
        f.with_suffix('.sculta').write_text(extra+door+obj)
        cmd=[sys.argv[1],'render','--scene','--strict','--camera',str(cam),'--out',str(f.with_suffix('.png')),str(f.with_suffix('.sculta'))]
        proc=subprocess.run(cmd,capture_output=True,text=True)
        f.with_suffix('.log').write_text(' '.join(cmd)+'\n'+proc.stdout+proc.stderr)
        proc.check_returncode()
        imgs.append(np.asarray(Image.open(f.with_suffix('.png')).convert('RGB')))
    d=np.any(imgs[0]!=imgs[1],axis=-1)
    counts[label]=int(d.sum())
    print(label,counts[label],'different pixels. Central rows',d[120:240,320].sum(),flush=True)
(out/'counts.json').write_text(json.dumps(counts))
assert not any(counts.values()), 'a fully occluded module changed the preview'
