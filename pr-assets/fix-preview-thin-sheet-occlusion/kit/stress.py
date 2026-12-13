"""Probe the tolerance boundary using nonintersecting opaque sheets."""
import json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image
out=Path('stress')
out.mkdir(exist_ok=True)
for d in [0.1,1,10,100]:
    cp=out/f'cam{d}.json'
    cp.write_text(json.dumps(dict(eye=[0,0,0],target=[0,d,0],up=[0,0,1],width=640,height=360,fov_y_degrees=42)))
    for gap in [0.0005,0.005,0.01,0.02,0.05,0.2,1]:
        wall='Wall=box(8,0.001,5) | move(0,4.9005,0)\nOutside=box(0.4,0.4,0.4) | move(30,0,0)\n'
        box=f'Hidden=box(1.9,0.6,1.4) | move(0,{5.201+gap},0)\n'
        counts=[]
        for tag,bin in zip(['base','fix'],sys.argv[1:],strict=True):
            frames=[]
            for kind,code in [('control',wall),('test',wall+box)]:
                stem=out/f'{tag}-{d}-{gap}-{kind}'
                src=str(stem)+'.sculta'
                Path(src).write_text(code)
                cmd=[bin,'render','--strict','--scene','--camera',str(cp),'--out',str(stem)+'.png',src]
                p=subprocess.run(cmd,capture_output=True,text=True)
                print(' '.join(cmd),p.stdout,p.stderr,'exit',p.returncode)
                p.check_returncode()
                frames.append(np.array(Image.open(str(stem)+'.png').convert('RGB')))
            counts.append(int(np.any(frames[0]!=frames[1],axis=2).sum()))
        print('target gap base fix',d,gap,*counts)
