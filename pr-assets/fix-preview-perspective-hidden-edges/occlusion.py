"""A control test that requires no reference renderer or image metric tuning."""
from pathlib import Path
import argparse,json,subprocess,hashlib
from PIL import Image,ImageChops
p=argparse.ArgumentParser()
p.add_argument("cli")
p.add_argument("out",type=Path)
p.add_argument("--check",action="store_true")
args=p.parse_args()
root=args.out.resolve()
root.mkdir(parents=True,exist_ok=True)
def render(tag,code,cam):
    (root/(tag+".sculta")).write_text(code)
    (root/(tag+".json")).write_text(json.dumps(cam)+"\n")
    prog=[args.cli,"render","--strict","--scene","--camera",tag+".json","--out",tag+".png",tag+".sculta"]
    r=subprocess.run(prog,cwd=root,capture_output=True)
    (root/(tag+".log")).write_bytes(r.stdout+r.stderr)
    r.check_returncode()
    return Image.open(root/(tag+".png")).convert("RGB")
def diff(a,b):
    delta=ImageChops.difference(a,b)
    channels=delta.split()
    peak=ImageChops.lighter(channels[0],ImageChops.lighter(channels[1],channels[2]))
    return dict(pixels=a.width*a.height-peak.histogram()[0],max=peak.getextrema()[1])
wall='Wall=box(8,0.2,5) | move(0,5,1.5) | mat("Wall",color=(0.86,0.56,0.16))\n'
hidden='Hidden=box(1.9,0.6,1.4) | move(0,7,1.5)\n'
side='Offscreen=box(0.4,0.4,0.4) | move(30,0,1.5)\n'
results={}
for mode in ('persp','ortho'):
    cam=dict(eye=[0,0,1.5],target=[0,10,1.5],up=[0,0,1],width=640,height=360)
    if mode=="persp":cam.update(fov_y_degrees=42)
    else:cam.update(ortho_height=4)
    for extra,more in [('regular',''),('side',side)]:
        key=mode+'-'+extra
        pure=render(key+'-control',wall+more,cam)
        with_hidden=render(key+'-test',wall+hidden+more,cam)
        results[key]=diff(pure,with_hidden)
        if mode=='persp' and extra=='side':
            reverse=render(key+'-reversed',hidden+more+wall,cam)
            results['order']=diff(reverse,with_hidden)
            opened=render('uncovered',hidden+more,cam)
            results['positive-control']=diff(opened,pure)
        for d in [1,3,10,30,100]:
            if mode!='persp' or extra!='side':continue
            changed=dict(cam,target=[0,d,1.5])
            a=render('target'+str(d)+'-control',wall+more,changed)
            b=render('target'+str(d)+'-test',wall+hidden+more,changed)
            results['target'+str(d)]=diff(a,b)
(root/'counts.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results))
if args.check:
    assert results['positive-control']['pixels']>5000
    assert all(v['pixels']==0 for k,v in results.items() if k!='positive-control'),results
