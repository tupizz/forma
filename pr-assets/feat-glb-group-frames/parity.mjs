import {readFileSync as read} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const {loadSculta}=await import(pathToFileURL(process.env.SCULTA+'/lib/index.mjs'));
const engine=await loadSculta();
function session(){
  const s=engine.createSession();
  for(const f of ['kit24.glb','cabinet.glb','scaled.glb']) s.insertAsset(f,read(f));
  return s;
}
function evaluate(s,code){
  const r=s.eval(code,{strict:true});
  assert.ok(r.ok,r.text);
  return Buffer.from(s.exportSceneBytes());
}
for(const name of ['corridor-default','corridor-frames','corridor-edit','cabinet-default','cabinet-frames','cabinet-edit','cabinet-mm','regroup','mixed','mixed-mm','empty','point-check','shared','reset','world','default-again']){
  const s=session();
  const bytes=evaluate(s,read(name+'.sculta','utf8'));
  const native=read('out/'+name+'.glb');
  assert.ok(native.equals(bytes),name);
  console.log(name,bytes.length,'identical bytes');
  s.free();
}
const s=session();
const before=evaluate(s,'load_scene("cabinet.glb")');
console.log(s.tx('checkpoint','baked'));
const framed=evaluate(s,'load_scene("cabinet.glb",frames=true)');
assert.ok(!before.equals(framed));
console.log(s.tx('checkpoint','hinge'));
for(const code of ['load_scene("scaled.glb",frames=true)','load_scene("cabinet.glb",frames=true,yup=false)','DoorLeft = DoorLeft | move(1,2,3)\nBad = missing_part']){
  assert.throws(()=>s.eval(code,{strict:true}),err=>{
    console.log(code,err.message);
    return /rigid|conflicting group frame|missing_part/.test(err.message);
  });
  assert.ok(Buffer.from(s.exportSceneBytes()).equals(framed));
}
const moved=evaluate(s,'HandleLeft = HandleLeft | move(0.06,-0.02,0.03)');
assert.ok(!moved.equals(framed));
console.log(s.tx('rollback','hinge'));
assert.ok(Buffer.from(s.exportSceneBytes()).equals(framed));
console.log(s.tx('rollback','baked'));
assert.ok(Buffer.from(s.exportSceneBytes()).equals(before));
assert.ok(evaluate(s,'load_scene("cabinet.glb",frames=true)').equals(framed));
console.log('PASS failure, recovery and checkpoint rollback');
s.free();
const mix=session();
const mixed=evaluate(mix,read('mixed.sculta','utf8'));
assert.ok(mixed.equals(read('out/mixed.glb')));
console.log(mix.tx('checkpoint','mixed'));
assert.throws(()=>mix.eval('group("Cabinet/Frame/Left","DoorLeft", pivot="origin")\ndel("missing")',{strict:true}),/missing/);
assert.ok(mixed.equals(Buffer.from(mix.exportSceneBytes())));
assert.ok(evaluate(mix,'load_scene("cabinet.glb")').equals(read('out/cabinet-default.glb')));
console.log(mix.tx('rollback','mixed'));
assert.ok(mixed.equals(Buffer.from(mix.exportSceneBytes())));
mix.free();
console.log('PASS mixed rollback, failed reset, default reload');
