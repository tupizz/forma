"""Move a strip's invisible end backward through the eye plane without touching its visible side."""
import subprocess,json,argparse,os
from pathlib import Path
import numpy as np
from PIL import Image
parser=argparse.ArgumentParser()
parser.add_argument('cli')
parser.add_argument('dir',type=Path)
parser.add_argument('--check',action='store_true')
args=parser.parse_args()
args.dir.mkdir(parents=True,exist_ok=True)
os.chdir(args.dir)
q={'eye':[0,0,1.5],'target':[0,5,1.5],'up':[0,0,1],'width':640,'height':360,'fov_y_degrees':54}
Path('frame.json').write_text(json.dumps(q)+'\n')
measurements={}
for material,expression in [('paint','vcolor(low=(1,0.04,0.01),high=(1,0.04,0.01),ao=0)'),('solid','mat("red",color=(1,0.04,0.01))')]:
    for case,start in [('front',.5),('behind',-1)]:
        tag=material+'-'+case
        code=f'Stripe=box(0.2,{5-start},0.7) | move(1.1,{(5+start)/2},1.5) | '+expression+'\n'
        Path(tag+'.sculta').write_text(code)
        for cmd in [('eval','--out',tag+'.glb'),('render','--camera','frame.json','--out',tag+'.png')]:
            r=subprocess.run([args.cli,cmd[0],'--strict','--scene',*cmd[1:],tag+'.sculta'],capture_output=True)
            Path(tag+'-'+cmd[0]+'.txt').write_bytes(r.stdout+r.stderr)
            r.check_returncode()
        rgb=np.array(Image.open(tag+'.png').convert('RGB')).astype(int)
        patch=rgb[163:197,460:560]
        measurements[tag]=dict(sample=rgb[180,510].tolist(),red_pixels=int((patch[:,:,0]>1.6*patch[:,:,1]).sum()),pixels=patch.shape[0]*patch.shape[1])
print(measurements)
Path('counts.json').write_text(json.dumps(measurements,indent=2))
if args.check:assert all(m['red_pixels']==m['pixels'] for m in measurements.values()),measurements
