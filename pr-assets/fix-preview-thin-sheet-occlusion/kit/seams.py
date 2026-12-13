from pathlib import Path
import json,math,sys
import numpy as np
from PIL import Image
for tag in sys.argv[1:]:
    for mode in ('flush','proud','open'):
        for angle in (0,30,60):
            root=Path('cab-'+tag)/(mode+str(angle))
            eye=np.array(json.loads((root/'cam.json').read_text())['eye'])
            extent,centre,_=json.loads((root/'geometry.json').read_text())['Module']
            a=math.radians(angle)
            forward=[-math.sin(a),math.cos(a),0]
            right=[math.cos(a),math.sin(a),0]
            scale=360/math.tan(math.radians(21))
            rgb=np.array(Image.open(root/'test.png').convert('RGB'))
            for sign in (-1,1):
                p=centre-eye+np.array(extent)*[sign*.5,-.5,0]
                unit=scale/np.dot(p,forward)
                x=round(480+unit*np.dot(p,right))
                # The 40 rows around mid-height are inside both front edges.
                y=round(360-p[2]*unit)
                red=rgb[y-20:y+20,x,0]
                print(tag,mode,angle,sign,x,y,'ink',sum(red<=115),'of',len(red),'range',red.min(),red.max())
