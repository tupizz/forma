"""A steel inspection shutter traverses a fixed edge. Units are metres."""
from pathlib import Path
import json,subprocess,sys,math
import numpy as np
from PIL import Image
out=Path(sys.argv[1]).resolve()
out.mkdir()
def pair(name,cam,base,extra):
    root=out/name
    root.mkdir()
    (root/'cam.json').write_text(json.dumps(cam))
    row={}
    for tag,exe in zip(('base','patch','joint'),sys.argv[2:]):
        images=[]
        for state,s in [('control',base),('loaded',base+extra)]:
            (root/(state+'.sculta')).write_text(s)
            img=tag+'-'+state+'.png'
            cmd=[exe,'render','--strict','--scene','--camera','cam.json','--out',img,state+'.sculta']
            p=subprocess.run(cmd,capture_output=True,text=True,cwd=root)
            (root/(tag+'-'+state+'.log')).write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr)
            p.check_returncode()
            images.append(np.asarray(Image.open(root/img).convert('RGB')))
        diff=np.any(images[0]!=images[1],axis=2)
        row[tag]={'total':int(diff.sum()),'rows':int(diff[130:230,320].sum())}
    return row
def box(k,s,p,c):
    fmt=lambda v: ','.join(f'{x:.12g}' for x in v)
    return f'{k}=box({fmt(s)}) | move({fmt(p)}) | mat("{k}",color=({fmt(c)}))\n'
def camera(x=0):
    return dict(eye=[x,0,0],target=[0,4.921,0],up=[0,0,1],width=640,height=360,fov_y_degrees=42)
steel=[.36,.59,.8]
body=box('Post',[.3,.3,.3],[40,0,0],steel)+box('Back',[8,.12,5],[0,6,0],[.35,.38,.45])
module=box('Carrier',[.68,.09,1.5],[.34,4.966,0],[1,.24,.05])
cases={}
for eye in [-.85,0,.85]:
    for j,mm in enumerate([-60,-15,-5,-2,0,2,5,15,60,320,800,60,0,-60]):
        cam=camera(eye)
        stop=mm/1000
        # The right edge of the opening is at 'stop'. Both slab faces must clear the edge ray.
        shutter=box('Gate',[4,.001,4],[stop+2,4.9005,0],steel)
        rail=''.join(box('Rail'+str(i),[6,.12,.06],[0,4.84,i*1.22],[.91,.7,.18]) for i in [-1,1]).replace('Rail-1','Bottom')
        label=f'slide-{eye}-{j:02}'
        vals=[eye*(1-y/4.921) for y in [4.900,4.901]]
        expected=stop>max(vals)
        data=pair(label,cam,body+shutter+rail,module)
        cases[label]=dict(eye=eye,mm=mm,ray=vals,exposed=expected,**data)
        (out/label/'geometry.json').write_text(json.dumps({'x':eye,'stop':stop}))
for kind in ['perspective','ortho']:
    cam=camera()
    if kind=='ortho':
        del cam['fov_y_degrees']
        cam['ortho_height']=3.78
    for dist in (0,100):
        depth=body+(box('Far',[1,.1,1],[500,dist,0],steel) if dist else '')
        for pose in ('covered','flush','open','glass'):
            front=4.9 if pose=='flush' else 4.921
            plate=box('Door',[8,.001,5],[0,4.9005,0],steel)
            if pose=='glass':plate=plate.replace('0.8))','0.8),alpha=0.4)')
            if pose=='open':plate=''
            part=box('Block',[.68,.09,1.5],[.34,front+.045,0],[1,.24,.05])
            key=f'{kind}-{dist}-{pose}'
            cases[key]=pair(key,cam,depth+plate,part)
# A vertical butt seam projects beyond the previous 2,048-step cut-off.
for h in [1.5,21.,22.,30.]:
    part=box('Insert',[.68,.09,h],[.34,4.945,0],steel)
    key=f'long-{h}'
    cases[key]=pair(key,camera(),body+box('Face',[8,.001,h],[0,4.9005,0],steel),part)
(out/'metrics.json').write_text(json.dumps(cases,indent=2))
for tag in ('base','patch','joint')[:len(sys.argv)-2]:
    slides=[r for r in cases.values() if 'exposed' in r]
    print(tag,'closed',sum(not r['exposed'] and r[tag]['rows']==0 for r in slides),'of',sum(not r['exposed'] for r in slides),'visible',sum(r['exposed'] and r[tag]['rows']>=90 for r in slides),'of',sum(r['exposed'] for r in slides))
    for k,r in cases.items():
        if 'exposed' not in r:print(tag,k,r[tag]['total'],r[tag]['rows'])
