"""End-to-end CPU time and peak resident memory of alternating CLI runs on macOS."""
import hashlib, json, os, platform, statistics, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
root, base, candidate = map(Path,sys.argv[1:4])
n = int(sys.argv[4])
dest = Path(sys.argv[5])
kit=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def busy():
    tasks=subprocess.check_output(['ps','-A','-o','comm='],text=True)
    return any(Path(t).name in ('cargo','rustc','wasm-opt','ld','clang','ld64') for t in tasks.splitlines())
cases={'door': (root/'cab-base/front/test.sculta',root/'cab-base/front/cam.json'),
       'yaw': (root/'cab-base/yaw30/test.sculta',root/'cab-base/yaw30/cam.json')}
for scene in ['archive','orrery']:
    for view in ['hero','inside','plan']:
        path=kit/'inputs'/scene
        if (path/(view+'.json')).exists():cases[scene+'-'+view]=(path/'scene.sculta',path/(view+'.json'))
for num in (128,512):
    cases[str(num)+'-slats']=(next((root/'bars-base').glob('*-'+str(num)+'-0-test.sculta')),kit/'originals/cam.json')
data={'system':platform.platform(),'units':['ms including startup and PNG','bytes maxrss'],'pairs':n,'binaries':[sha(t) for t in (base,candidate)],'cases':{}}
rng=np.random.default_rng(135)
with tempfile.TemporaryDirectory() as tmp:
    for name,(scene,cam) in cases.items():
        samples=[]
        hashes={}
        out=Path(tmp)/'frame.png'
        for j in range(n+2):
            if n>=16 and j%5==0:assert not busy(),'another compiler is active'
            row=[None,None]
            for i in ([0,1] if j%2==0 else [1,0]):
                args=[[base,candidate][i],'render','--strict','--scene','--camera',cam,'--out',out,scene]
                s=time.perf_counter_ns()
                p=subprocess.Popen(args, stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                _,rc,usage=os.wait4(p.pid,0)
                row[i]=[(time.perf_counter_ns()-s)/1e6,usage.ru_maxrss]
                p.returncode=os.waitstatus_to_exitcode(rc)
                assert p.returncode==0,(args,p.returncode)
                h=sha(out)
                assert hashes.setdefault(i,h)==h
            if j>=2:samples.append(row)
        v=np.asarray(samples)
        d=v[:,1,0]-v[:,0,0]
        st=dict(medians=np.median(v,axis=0).tolist(),delta_ms=float(np.median(d)),relative=float(np.median(d/v[:,0,0]))*100,
                boot95=np.percentile(np.median(rng.choice(d,size=(10000,n)),axis=1),[2.5,97.5]).tolist())
        print(name,*[round(i[0],3) for i in st['medians']],round(st['relative'],2),'%',flush=True)
        data['cases'][name]=dict(summary=st,samples=samples,png=hashes)
        dest.write_text(json.dumps(data,indent=2))
