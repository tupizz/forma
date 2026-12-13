"""Sample interior rays to both side walls in a yawed camera frame."""
import json,sys,subprocess,math
from pathlib import Path
from PIL import Image
import numpy as np
exe,folder=sys.argv[1:]
out=Path(folder)
out.mkdir()
rows=[]
# relative scale, width, height, slope, target forward distance, start relative to eye, thickness and gap
variants=[(1,640,360,0,d,-2,.12,.01) for d in [.1,1,2,5,20,1000]]
variants += [(s,w,h,a,5,y,t,g) for s,w,h,a,y,t,g in [
(.1,320,180,.1,-2,.12,.01),(100,1280,720,-.1,-2,.12,.01),
(1,513,513,.05,-2,.12,.01),(1,1920,1080,0,-2,.12,.01),
(1,640,360,.12,.2,.12,.01),(1,640,360,-.12,.00049,.12,.01),
(1,640,360,.12,.00051,.12,.01),(1,640,360,0,-2,.001,.0005),
(1,1280,720,.08,-2,.0001,.0001),(1,640,360,0,-2,.12,.00001)]]
for i,(s,w,h,a,d,y,t,g) in enumerate(variants):
    k=h/2/math.tan(math.radians(27))
    for sign in [-1,1]:
        cam=dict(eye=[0,0,0],target=[a*d*s,d*s,0],up=[0,0,1],width=w,height=h,fov_y_degrees=54)
        dest=out/f'{i}.json'
        dest.write_text(json.dumps(cam))
        py,px=np.indices((h,w))
        u=(px+.5-w/2)/k
        v=(h/2-py-.5)/k
        dx=(a+u)/math.hypot(1,a)
        dy=(1-u*a)/math.hypot(1,a)
        hit=(u*sign>.35)&(u*sign<.52)&(abs(v)<.04)
        dist=1.04*sign/dx[hit]
        rear=dist*(1.04+t+g)/1.04
        assert (dist>0).all() and (dist<rear).all() and (dist*dy[hit]>y).all() and (rear*dy[hit]<5.5).all() and (abs(v[hit]*dist)<.26).all()
        wall=f'Wall=box({.14*s},{(6.5-y)*s},{2.7*s}) | move({sign*(1.04+t+g+.07)*s},{(6.5+y)*.5*s},0) | mat("steel",color=(.48,.56,.66))\n'
        bar=f'Bar=box({t*s},{(5.5-y)*s},{.54*s}) | move({sign*(1.04+t/2)*s},{(5.5+y)*.5*s},0) | mat("green",color=(.02,1,.04))\n'
        for order,code in [('front',bar+wall),('back',wall+bar)]:
            path=out/f'{i}_{sign}_{order}.sculta'
            path.write_text(code.replace('(.','(0.').replace(',.',',0.'))
            png=path.with_suffix('.png')
            p=subprocess.run([exe,'render','--scene','--strict','--camera',dest,'--out',png,path],capture_output=True,text=True)
            if p.returncode:raise RuntimeError(p.stderr+p.stdout)
            rgb=np.asarray(Image.open(png).convert('RGB'))[hit]
            miss=int((rgb[:,1]<=1.6*rgb[:,0]).sum())
            rows.append([i,sign,order,len(rgb),miss])
            if miss:print(rows[-1])
(out/'rows.json').write_text(json.dumps(rows))
print('renders, samples, misses',len(rows),sum(x[-2] for x in rows),sum(x[-1] for x in rows))
