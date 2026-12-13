from pathlib import Path
import json,sys
from PIL import Image
from math import tan,radians
def pic(path):return Image.open(path).convert("RGB")
def check_cycles(out):
    focal=180/tan(radians(21))
    data=[]
    for w in (0,.004,.02,.08):
        im,ctrl=(pic(out/f'w{w}-{mode}.png') for mode in ('test','control'))
        assert im.size==ctrl.size==(640,360)
        assert not ctrl.getbbox()
        a=im.crop((304,120,336,240)).getchannel('R')
        expected=w*.5*focal/4.901
        measured=sum(i*n for i,n in enumerate(a.histogram()))/(255*120)
        print('slot',w,'expected',round(expected,6),'measured',round(measured,6),'center ray sample hits aperture?',w*focal/4.901>1)
        assert abs(measured-expected)<.03
        if w==0:assert not im.getbbox()
        else:assert measured>0
        data.append(dict(gap_mm=w*1000,expected_px=expected,measured_px=measured,pixel_centres_inside=int(2*(expected+.5).__floor__())))
    (out/'measurements.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=="__main__":check_cycles(Path(sys.argv[1]))
