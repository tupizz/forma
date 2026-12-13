import sys,subprocess
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent/'originals'/'yaw30'
out=Path(sys.argv[1]).resolve()
out.mkdir()
(out/'cam.json').write_bytes((root/'cam.json').read_bytes())
assert 4.9005-.0005==4.94-.04
s=''.join(x for x in (root/'test.sculta').read_text().splitlines(True) if x.startswith(('LDoor=','Module=','Post='))).replace('4.951000000000','4.940000000000')
assert '4.940000000000' in s
(out/'tie.sculta').write_text(s)
for cli in sys.argv[2:]:
    tag=Path(cli).parents[1 if Path(cli).parents[1].name!="target" else 2].name
    cmd=[cli,'render','--scene','--strict','--camera','cam.json','--out',tag+'.png','tie.sculta']
    p=subprocess.run(cmd,cwd=out,text=True,capture_output=True)
    (out/(tag+'.log')).write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr+'exit '+str(p.returncode))
    p.check_returncode()
    pic=Image.open(out/(tag+'.png')).convert('RGB')
    from collections import Counter
    print(tag,Counter(pic.getpixel((429,y)) for y in range(288,328)))
