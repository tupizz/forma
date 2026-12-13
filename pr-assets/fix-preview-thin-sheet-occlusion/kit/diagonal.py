"""A module edge crosses the shared diagonal at an integer sample on the view axis."""
import subprocess, json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(sys.argv[1])
root.mkdir()
results={}
for angle in [0, 5, 17, 28, 45, 60, 70, 75]:
    for h in (1.38,1.4,1.42):
        for rotated in [False,True]:
            a=math.radians(angle)
            key=f'{angle}-{h}-{int(rotated)}'
            c=root/key
            c.mkdir()
            (c/'cam.json').write_text(json.dumps(dict(eye=[math.sin(a)*4.9,4.9*(1-math.cos(a)),0],target=[0,4.9,0],up=[0,0,1],width=640,height=360,fov_y_degrees=42)))
            door='Door=box(6,0.001,4) | move(0,4.9005,0)\n'
            # Local x=0 front edge on camera axis, extending inside the panel footprint.
            x=-.011*math.tan(a)
            part=f'Block=box(0.65,0.08,{h}) | move({x+.325},4.951,0)\n'
            assert abs(x)+.65+.091*math.tan(a)<3
            row={}
            for tag,exe in zip(['base','patch','joint'],sys.argv[2:]):
                imgs=[]
                for name,src in [('empty',door),('full',part+door if rotated else door+part)]:
                    p=c/(name+'.sculta')
                    p.write_text(src)
                    out=c/(tag+name+'.png')
                    subprocess.run([exe,'render','--strict','--scene','--camera',c/'cam.json','--out',out,p],check=True,stdout=subprocess.DEVNULL)
                    imgs.append(np.asarray(Image.open(out).convert('RGB')))
                mask=np.any(imgs[0]!=imgs[1],axis=2)
                row[tag]=int(mask.sum())
                if row[tag]:print(key,tag,row[tag],np.where(mask)[0][:3],np.where(mask)[1][:3])
            results[key]=row
(root/'data.json').write_text(json.dumps(results,indent=2))
for tag in next(iter(results.values())):
    print(tag,'failed',sum(d[tag]>0 for d in results.values()),'of',len(results),'pixels',sum(d[tag] for d in results.values()))
