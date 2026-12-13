from pathlib import Path
import sys,subprocess
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent/'originals'
dest=Path(sys.argv[1]).resolve()
dest.mkdir()
for cli in sys.argv[2:]:
    tag=Path(cli).parents[1 if Path(cli).parents[1].name!="target" else 2].name
    def render(case,text):
        path=dest/(tag+'-'+case)
        path.with_suffix('.sculta').write_text(text)
        cmd=[cli,'render','--scene','--strict','--camera',str(root/'cam.json'),'--out',str(path.with_suffix('.png')),str(path.with_suffix('.sculta'))]
        p=subprocess.run(cmd,capture_output=True,text=True)
        path.with_suffix('.log').write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr+'\nexit '+str(p.returncode))
        p.check_returncode()
        return np.array(Image.open(path.with_suffix('.png')).convert('RGB'))
    for slope in [1,2,3,4,5,8]:
        fold=(root/'fold.sculta').read_text().replace('-1,4.5',f'-0.3,{5-.3*slope}').replace('(1,4.5',f'(0.3,{5-.3*slope}').replace('1,5.1','0.3,5.1')
        a=render('slope'+str(slope),fold)
        print(tag,'fold slope',slope,'red',a[180,320,0],'adjacent',a[180,321,0],'darker',(a[100:260,320,0]<a[100:260,321,0]).sum())
    for offset in [0,10,30,100]:
        a,b=[render(f'gap{offset}-{role}',(root/f'w0.004-{role}.sculta').read_text().replace('4.951',str(4.951+offset/1000))) for role in ('control','test')]
        print(tag,'4 mm slot, clearance mm',10+offset,'changed',np.any(a!=b,2).sum(),'central',np.any(a!=b,2)[120:240,320].sum())
