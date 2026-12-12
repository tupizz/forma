"""Generate independent small input documents. Never modify an exported GLB."""
from pathlib import Path
import os,json,struct,subprocess
def fixture(name,nodes,roots):
    buf=struct.pack('<9f',0,0,0,1,0,0,0,1,0)
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=roots)],nodes=nodes,
        meshes=[dict(primitives=[dict(attributes=dict(POSITION=0))])],
        buffers=[dict(byteLength=len(buf))],bufferViews=[dict(buffer=0,byteLength=len(buf))],
        accessors=[dict(bufferView=0,componentType=5126,count=3,type='VEC3',min=[0,0,0],max=[1,1,0])])
    data=json.dumps(doc).encode()
    data+=b' '*(-len(data)%4)
    Path(name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(data)+len(buf),len(data),0x4e4f534a)+data+struct.pack('<II',len(buf),0x004e4942)+buf)
leaf=dict(mesh=0,name='Leaf')
fixture('anonymous',[dict(children=[1]),leaf],[0])
fixture('duplicate',[dict(name='Hinge',children=[1]),leaf,dict(name='Hinge',children=[3]),dict(mesh=0,name='Other')],[0,2])
fixture('open',[dict(name='Open',children=[1]),leaf],[0])
for name,msg in [('scaled','rigid'),('anonymous','named parents'),('duplicate','ambiguous'),('gpu','GPU instancing'),('open','')]:
    cmd=[os.environ['HEAD'],'eval','--strict','--scene','--out','out/unexpected.glb']
    code='load_scene("'+name+'.glb", frames=true)'
    result=subprocess.run(cmd,input=code,text=True,capture_output=True)
    print(code,result.returncode,result.stdout,result.stderr,flush=True)
    assert result.returncode and msg in result.stderr+result.stdout
    assert not Path('out/unexpected.glb').exists()
