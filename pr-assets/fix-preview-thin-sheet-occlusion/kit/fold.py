from pathlib import Path
from PIL import Image
import subprocess,sys,json,numpy as np
out=Path(sys.argv[1]).resolve()
out.mkdir()
for key,profile in [('fold','(-1,4.5),(0,5),(1,4.5),(1,5.1),(-1,5.1)'),('ridge','(-1,5),(0,4.5),(1,5),(1,5.1),(-1,5.1)')]:
    src=f'Panel=extrude2d([{profile}],-1,1) | mat("white",color=(1,1,1))\nPost=box(0.4,0.4,0.4) | move(30,0,0)\n'
    (out/(key+'.sculta')).write_text(src)
    for target in [1,10,100]:
        cam=dict(eye=[0,0,0],target=[0,target,0],up=[0,0,1],width=640,height=360,fov_y_degrees=42)
        cp=out/f'cam{target}.json'
        cp.write_text(json.dumps(cam))
        for cli in sys.argv[2:]:
            tag=Path(cli).parents[1 if Path(cli).parents[1].name!="target" else 2].name
            f=out/f'{tag}-{key}-{target}.png'
            cmd=[cli,'render','--strict','--scene','--camera',str(cp),'--out',str(f),str(out/(key+'.sculta'))]
            p=subprocess.run(cmd,capture_output=True,text=True)
            f.with_suffix('.log').write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr+'exit '+str(p.returncode))
            p.check_returncode()
            rgb=np.asarray(Image.open(f).convert('RGB'))
            strip=rgb[100:260,320,0]
            print(key,target,tag,'ink',int((strip<=115).sum()),'of 160','range',strip.min(),strip.max(),flush=True)
