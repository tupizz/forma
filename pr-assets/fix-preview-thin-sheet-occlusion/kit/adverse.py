from pathlib import Path
import subprocess,sys
import numpy as np
from PIL import Image
src=Path(__file__).resolve().parent/'originals'
dest=Path(sys.argv[1]).resolve()
dest.mkdir()
for n in (0,8,32,128,512):
    # Slats rotate in XZ; the nearest projected cross-section stays well above
    # the optical centre. Thickness < pitch, separate in Y. AABBs overlap.
    bars=''.join(f'Blade{i}=box(3,0.0005,0.004) | rot(0,45,0) | move(-0.25,{3+i*.002:.6f},0.8)\n' for i in range(n))
    for gap in (0,.004):
        for cli in sys.argv[2:]:
            tag=Path(cli).parents[1 if Path(cli).parents[1].name!="target" else 2].name
            key=f'{tag}-{n}-{gap}'
            frames=[]
            for role in ('control','test'):
                f=dest/(key+'-'+role)
                script=Path(str(f)+'.sculta')
                png=Path(str(f)+'.png')
                script.write_text((src/f'w{gap}-{role}.sculta').read_text()+bars)
                cmd=[cli,'render','--scene','--strict','--camera',str(src/'cam.json'),'--out',str(png),str(script)]
                p=subprocess.run(cmd,text=True,capture_output=True)
                Path(str(f)+'.log').write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr+'\nexit '+str(p.returncode))
                p.check_returncode()
                frames.append(np.array(Image.open(png).convert('RGB')))
            d=np.any(frames[0]!=frames[1],axis=2)
            print(key,'all',d.sum(),'mid',d[160:200,320].sum(),flush=True)
