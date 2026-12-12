"""Run in a fresh directory with finial.sculta. Arguments are the two CLI paths."""
import hashlib, subprocess, sys, shlex
from pathlib import Path

source = Path('finial.sculta').read_text()
key = 'segs=0,exact=false'
square = source.split('(0,[')[1].split('])')[0]
equal = source.split('(42,[')[0] + '(42,[' + square + '])],' + source.split('])],')[1]
cases = {str(i): f'segs={i},exact=false' for i in [*range(10),127,128,129]}
cases.update(pos='0', alias='segments=0', implicit='segs=0', exact='exact=true',
             exact0='segs=0,exact=true', exact8='segs=8,exact=true',
             negative='segs=-1', fraction='segs=1.5',
             equal0='segs=0', equal8='segs=8', equal128='segs=128', equalExact='exact=true')
assert len(sys.argv) == 3 and key in source
hashes = {}
for build, exe in zip(('main','fixed'), sys.argv[1:]):
    for name, arg in cases.items():
        label = build + '-' + name
        script = (equal if name.startswith('equal') else source).replace(key,arg)
        src = Path('finial.sculta' if name=='0' else label+'.sculta')
        if name!='0': src.write_text(script)
        print(script, end='')
        zero = name in ('0','pos','alias','implicit')
        mismatch = name.startswith('exact') or (zero and build=='main')
        invalid = name in ('negative','fraction')
        for suffix in ('', '-repeat'):
            glb = Path(label+suffix+'.glb')
            assert not glb.exists(), glb
            cmd = ['eval','--strict','--scene','--out',str(glb),str(src)]
            p = subprocess.run([exe,*cmd],capture_output=True,text=True)
            print(build, shlex.join(cmd), 'exit', p.returncode)
            print('stdout:',p.stdout,'stderr:',p.stderr,sep='\n')
            log = p.stdout+p.stderr
            if invalid or mismatch:
                assert p.returncode==1 and not glb.exists()
                assert ('whole numbers' if invalid else 'same vertex count') in log
                break
            assert p.returncode==0 and 'WT=ok NM=0 B=0 g=0' in log
            count = 0 if zero else int(name) if name.isdigit() else None
            clamp = count is not None and not 8<=count<=128
            assert ('WARN:' in log)==clamp
            if clamp: assert f'segs={count} clamped to {min(128,max(8,count))}' in log
            if count is not None:
                n = min(128,max(8,count))
                assert f'V={2*n} F={n+2} ' in log
            else: assert 'V=8 F=6 ' in log
            h = hashlib.sha256(glb.read_bytes()).hexdigest()
            print(h,glb)
            assert hashes.setdefault(label,h)==h
for label,h in hashes.items():
    if label.startswith('main-'): assert hashes[label.replace('main-','fixed-')]==h
for name in ['pos','alias','implicit',*map(str,range(9))]:
    assert hashes['fixed-'+name]==hashes['main-8']
for name in ['equal0','equal8','equal128']:
    assert hashes['fixed-'+name]==hashes['main-equalExact']
assert hashes['fixed-129']==hashes['main-128']
print(len(cases),'cases per CLI,',len(hashes),'successful exports repeated and checked')
