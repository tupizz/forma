from pathlib import Path
from PIL import Image
import subprocess,sys,json,numpy as np,math
out=Path(sys.argv[1]).resolve()
out.mkdir()
# The same module edge is behind a broad flat sheet or centred in a slot.
# All front sheets have the same colour. Backstop and post hold normalization fixed.
for width in [0,.004,.02,.08]:
    src='Post=box(0.4,0.4,0.4) | move(30,0,0)\nBack=box(8,0.1,5) | move(0,6,0)\n'
    if width==0:
        src+='Door=box(8,0.001,5) | move(0,4.9005,0)\n'
    else:
        for key,sign in [('Left',-1),('Right',1)]:
            src+=f'{key}=box({4-width/2},0.001,5) | move({sign*(2+width/4)},4.9005,0)\n'
    cam=dict(eye=[0,0,0],target=[0,100,0],up=[0,0,1],width=640,height=360,fov_y_degrees=42)
    cp=out/'cam.json'
    cp.write_text(json.dumps(cam))
    for cli in sys.argv[2:]:
        tag=Path(cli).parents[1 if Path(cli).parents[1].name!="target" else 2].name
        frames=[]
        for role,more in [('control',''),('test','Module=box(0.6,0.08,1.4) | move(0.3,4.951,0)\n')]:
            path=out/f'w{width}-{role}.sculta'
            if not path.exists():path.write_text(src+more)
            f=out/f'{tag}-w{width}-{role}.png'
            cmd=[cli,'render','--strict','--scene','--camera',str(cp),'--out',str(f),str(path)]
            p=subprocess.run(cmd,capture_output=True,text=True)
            f.with_suffix('.log').write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr+'exit '+str(p.returncode))
            p.check_returncode()
            frames.append(np.asarray(Image.open(f).convert('RGB')))
        delta=np.any(frames[0]!=frames[1],2)
        print('width',width,'px',round(width*180/math.tan(math.radians(21))/4.9,3),tag,'all',int(delta.sum()),'edge',int(delta[120:240,320].sum()),'red',*[int(a[180,320,0]) for a in frames])
