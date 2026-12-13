import json, sys, subprocess
from pathlib import Path
from PIL import Image
import numpy as np
cli,tag=sys.argv[1:]
root=Path(tag)
def render(folder,name,src,args):
    out=root/folder/(name+'.png')
    out.parent.mkdir(exist_ok=True,parents=True)
    cmd=[cli,'render','--scene','--strict',*args,'--out',str(out),str(src)]
    p=subprocess.run(cmd,capture_output=True,text=True)
    print(' '.join(cmd),p.stdout,p.stderr,'exit',p.returncode,flush=True)
    p.check_returncode()
    return np.array(Image.open(out).convert('RGB'))
def box(name,w,d,h,x,y,s,r=0):
    return f'{name}=box({w*s},{d*s},{h*s}) | rot(0,0,{r}) | move({x*s},{y*s},0) | mat("Gold",color=(0.86,0.56,0.16))\n'
rows={}
def variant(name,scale=1,eye=0,fov=42,angle=0,side=0,width=1.9,y=7,partial=False,hidden_angle=0):
    cam=dict(eye=[0,eye*scale,0],target=[0,(eye+10)*scale,0],up=[0,0,1],width=640,height=360,fov_y_degrees=fov)
    wall=box('Wall',8,.2,5,-4 if partial else 0,5,scale,angle)
    added=box('Object',width,.6,1.4,0,y,scale,hidden_angle)
    off=box('Outside',.4,.4,.4,50,eye+side,scale) if side is not None else ''
    frames=[]
    for suffix,code in [('wall',wall+off),('covered',wall+added+off),('open',added+off)]:
        stem=name+'-'+suffix
        path=root/'cases'/stem
        path.parent.mkdir(exist_ok=True,parents=True)
        path.with_suffix('.sculta').write_text(code)
        path.with_suffix('.json').write_text(json.dumps(cam))
        frames.append(render('cases',stem,path.with_suffix('.sculta'),['--camera',str(path.with_suffix('.json'))]))
    a,b,c=frames
    mask=np.any(a!=b,axis=2)
    rows[name]=dict(changed=int(mask.sum()),left=int(mask[:,:315].sum()),right=int(mask[:,325:].sum()),ink=int((c[:,:,0]<100).sum()),center=int(c[180,320,0]),open_colors=len(np.unique(c.reshape(-1,3),axis=0)))
for label,params in dict(normal={},far=dict(eye=-45),near=dict(eye=2),wide=dict(fov=87),zoom=dict(fov=24),small=dict(scale=.1),large=dict(scale=100),tilted=dict(angle=23),edgeon=dict(hidden_angle=89.95),oblique=dict(hidden_angle=43),behind=dict(side=-1),front=dict(side=.3),absent=dict(side=None),partial=dict(partial=True),thin=dict(width=.032),flush=dict(y=5.2),proud=dict(y=4.5),close=dict(y=5.41),grazing=dict(angle=48),seam=dict(y=5.2,width=.04),tiltclean=dict(hidden_angle=43,side=None)).items():
    variant(label,**params)
(root/'metrics.json').write_text(json.dumps(rows,indent=2))
for scene in ['archive','orrery']:
    path=Path(__file__).resolve().parent/'inputs'/scene
    for c in sorted(path.glob('*.json')):
        if c.stem not in ['hero','inside','detail','plan']:continue
        render(scene,c.stem,path/'scene.sculta',['--camera',str(c)])
    for v in ['quad','iso','top']:
        render(scene,v,path/'scene.sculta',['--view',v])
