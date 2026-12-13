import json, sys, math, subprocess
from pathlib import Path
from PIL import Image
import numpy as np
cli, dest=sys.argv[1:]
out=Path(dest).resolve()
out.mkdir()
def run(name,angle=0,dist=10,scale=1,th=.001,gap=.01,w=960,near=-.2,mode="hidden"):
    root=out/name
    root.mkdir()
    a=math.radians(angle)
    f=np.array([-math.sin(a),math.cos(a),0])
    r=np.array([f[1],-f[0],0])
    front=np.array([0,4.9,0])
    eye=front-f*4.9
    h=w*3//4
    camera=dict(eye=(eye*scale).tolist(),target=((eye+dist*f)*scale).tolist(),up=[0,0,1],width=w,height=h,fov_y_degrees=42)
    data={}
    def box(key,s,p,color):
        data[key]=[list(np.array(s)*scale),list(np.array(p)*scale),color]
    blue=[.32,.62,.78]
    grey=[.32,.36,.39]
    gold=[.98,.63,.12]
    for i in [-1,1]:
        k='L' if i<0 else 'R'
        box(k+'Door',[1.196,th,2.8],[i*.602,4.9+th/2,0],blue)
        box(k+'Return',[.002,.31,2.8],[i*1.199,5.055,0],grey)
        box(k+'Handle',[.046,.045,.42],[i*.108,4.8375,0],gold)
        for j in [-1,1]:
            box(k+('Top' if j>0 else 'Bottom'),[.046,.04,.034],[i*.108,4.88,j*.193],grey)
        for j in range(4):
            box(k+'Vent'+str(j),[.65,.023,.038],[i*.602,4.8885,-.89+.084*j],grey)
    box('Back',[2.4,.004,2.8],[0,5.212,0],grey)
    if near is not None:
        box('Post',[.4,.4,2.8],eye+r*6+f*(near+.2*(abs(f[0])+abs(f[1]))),grey)
    if mode=="open":
        del data['LDoor']
    base=dict(data)
    dep={'flush':0,'proud':-.017}.get(mode,th+gap)
    size=np.array([.58,.08,.74])
    mid=np.array([-.605,4.9+dep+.04,.28])
    box('Module',size,mid,[.93,.22,.13])
    # Test all extreme rays against the front of the left panel.
    xz=[]
    for sign in np.ndindex(2,2,2):
        v=mid+(np.array(sign)-.5)*size-eye
        pt=eye+v*((4.9-eye[1])/v[1])
        xz.append(pt[[0,2]])
    blocked=all(-1.2<x<-.004 and -1.4<z<1.4 for x,z in xz) and dep>0 and mode!='open'
    if mode=='hidden': assert blocked
    (root/'geometry.json').write_text(json.dumps(data))
    (root/'cam.json').write_text(json.dumps(camera))
    frames=[]
    fmt=lambda vals:','.join(f'{x:.12f}' for x in vals)
    for label,parts in [('control',base),('test',data)]:
        src=''.join(f'{key}=box({fmt(s)}) | move({fmt(p)}) | mat("{key}",color=({fmt(c)}))\n' for key,(s,p,c) in parts.items())
        (root/(label+'.sculta')).write_text(src)
        cmd=[cli,'render','--strict','--scene','--camera','cam.json','--out',label+'.png',label+'.sculta']
        p=subprocess.run(cmd,cwd=root,capture_output=True,text=True)
        (root/(label+'.log')).write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr+'\nexit '+str(p.returncode))
        p.check_returncode()
        frames.append(np.array(Image.open(root/(label+'.png')).convert('RGB')).astype(int))
    delta=frames[1]-frames[0]
    diff=np.any(delta!=0,2)
    Image.fromarray((diff*255).astype('uint8')).save(root/'delta.png')
    print(name,int(diff.sum()),'brighter',int((delta[:,:,0]>0).sum()),'blocked',blocked,'x,z min/max',np.round(np.min(xz,0),5),np.round(np.max(xz,0),5),flush=True)
run('front')
for t in [.1,1,3,30,100]: run('target'+str(t),dist=t)
for v in [0,.001,.005,.015,.02,.05]: run('gap'+str(v),gap=v)
for v in [.0002,.003,.01,.02]: run('sheet'+str(v),th=v)
for v in [.01,.1,100,1000]: run('scale'+str(v),scale=v)
for v in [320,640,1920]: run('width'+str(v),w=v)
for v in [None,.001,.01,.1,1,3]: run('near'+str(v),near=v)
for v in [5,15,30,45,60]:
    run('yaw'+str(v),angle=v)
    run('yawNoPost'+str(v),angle=v,near=None)
for mode in ['open','proud','flush']:
    for v in [0,30,60]: run(mode+str(v),angle=v,mode=mode)
