import json,os,subprocess
from pathlib import Path
p=subprocess.Popen([os.environ["MCP"],"--root",str(Path.cwd())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def rpc(method,params,i=1):
    req=dict(jsonrpc='2.0',method=method,params=params)
    if i:req['id']=i
    p.stdin.write(json.dumps(req)+'\n')
    p.stdin.flush()
    if i:
        resp=json.loads(p.stdout.readline())
        print(json.dumps(resp))
        return resp['result']
rpc("initialize",dict(protocolVersion="2024-11-05",capabilities={},clientInfo=dict(name='frame-test',version='1')))
rpc("notifications/initialized",{},None)
def call(name,fail=False,**args):
    result=rpc("tools/call",dict(name=name,arguments=args))
    assert result.get("isError",False)==fail,result
def check(name):
    call('export',path='out/native.glb',scene=True)
    assert Path('out/native.glb').read_bytes()==Path('out/cabinet-'+name+'.glb').read_bytes()
call('eval',code='load_scene("cabinet.glb")',strict=True)
call('tx',action='checkpoint',tag='before')
call('eval',code='load_scene("cabinet.glb", frames=true)',strict=True)
call('tx',action='checkpoint',tag='frames')
check('frames')
call('eval',code='load_scene("scaled.glb", frames=true)',strict=True,fail=True)
check('frames')
call('eval',code='HandleLeft = HandleLeft | move(0.06,-0.02,0.03)',strict=True)
check('edit')
for tag,mode in [('frames','frames'),('before','default')]:
    call('tx',action='rollback',tag=tag)
    check(mode)
call('eval',code=Path('mixed.sculta').read_text(),strict=True)
call('tx',action='checkpoint',tag='mixed')
def mixed_check():
    call('export',path='out/mcp.glb',scene=True)
    assert Path('out/mcp.glb').read_bytes()==Path('out/mixed.glb').read_bytes()
mixed_check()
call('eval',code='group("Cabinet/Frame/Left","DoorLeft",pivot="origin")\ndel("missing")',strict=True,fail=True)
mixed_check()
call('eval',code='load_scene("cabinet.glb")',strict=True)
check('default')
call('tx',action='rollback',tag='mixed')
mixed_check()
p.stdin.close()
assert p.wait(timeout=10)==0
print('PASS native MCP transactions')
