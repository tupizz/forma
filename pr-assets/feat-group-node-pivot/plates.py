"""Lay out the unmodified Blender views, label the measured distances and mark the sign."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os,json

root=Path("out")
m=json.loads((root/"measurements.json").read_text())
def font(size):
    for path in [os.getenv("FONT"),"DejaVuSans-Bold.ttf","Arial Bold.ttf","/System/Library/Fonts/Supplemental/Arial Bold.ttf"]:
        if path:
            try: return ImageFont.truetype(path,size)
            except OSError: pass
    return ImageFont.load_default(size=size)

def sheet(file, titles, rows):
    w,h,gap=600,493,6
    im=Image.new("RGB",(len(titles)*(w+gap)-gap,82+len(rows)*(h+gap)-gap),"#142331")
    d=ImageDraw.Draw(im)
    for i,title in enumerate(titles):
        x=i*(w+gap)
        d.text((x+24,40),title,fill="#ffffff",font=font(36),anchor="lm")
        for j,row in enumerate(rows):
            tag,label=row[i]
            y=82+j*(h+gap)
            src=Image.open(root/(tag+".png")).convert("RGB")
            im.paste(src.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            if file=="corridor":
                u,v=m["screen_px"][tag]
                u=x+round(u*w/900)
                v=y+round(v*h/740)
                d.ellipse((u-20,v-20,u+20,v+20),outline="#ffdc58",width=4)
            d.rounded_rectangle((x+16,y+h-62,x+40+d.textlength(label,font=font(28)),y+h-14),radius=7,fill="#142331")
            d.text((x+28,y+h-39),label,font=font(28),anchor="lm",fill="#ffb78b" if "main" in tag and j==len(rows)-1 else "white")
    im.save(root/(file+".png"))

def drift(tag):
    return f'{m[tag]["stand"]["center_error"]:.3f} m drift'
sheet("monitor",["Default origin",'pivot="base"',"Blender reference"],[
    [(n+"-0","At rest") for n in ["monitor-main","monitor-base","reference"]],
    [(n+"-30","30°   /   "+drift(n+"-30")) for n in ["monitor-main","monitor-base"]]+[("reference-30","30°   /   Stand fixed")]])
sheet("corridor",["Default origin","Explicit Bay1 pivot","Original Blender GLB"],[
    [(n,'90°   /   %.3f m sign error'%m[n]["sign_error"]) for n in ("corridor-main","corridor-bay")]+[("kit24","90°   /   Reference")]])
sheet("hinge",["Door at rest","Quarter turn"],[[("hinge-0","0°"),("hinge-90","90°")]])
