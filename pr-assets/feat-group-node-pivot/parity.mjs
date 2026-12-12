import {readFileSync as read} from "node:fs";
import assert from "node:assert/strict";
import {pathToFileURL} from "node:url";
const {loadSculta} = await import(pathToFileURL(process.env.SCULTA + "/lib/index.mjs"));
const engine = await loadSculta();
for (const [input, native] of Object.entries({base:"monitor-base", monitor:"monitor-default", hinge:"hinge", corridor:"corridor-default", bay:"corridor-bay"})) {
  const s = engine.createSession();
  s.insertAsset("kit24.glb",read("kit24.glb"));
  const result = s.eval(read(input+".sculta","utf8"));
  assert.ok(result.ok,result.text);
  const bytes = Buffer.from(s.exportSceneBytes());
  const reference = read("out/"+native+".glb");
  const json = b=>JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
  assert.deepEqual(json(bytes).nodes,json(reference).nodes);
  assert.ok(bytes.equals(reference));
  console.log(input, "node JSON identical, byte equality",bytes.equals(reference));
  s.free();
}
const s=engine.createSession();
function check(code) {
  const r=s.eval(code);
  assert.ok(r.ok,r.text);
  const b=Buffer.from(s.exportSceneBytes());
  const n=JSON.parse(b.subarray(20,20+b.readUInt32LE(12))).nodes;
  return n.find(x=>x.name==="g")?.translation?.map(v=>v===0 ? 0 : v);
}
assert.deepEqual(check('a = box(2,2,2,at=(4,0,1)) | group("g",pivot="base")'),[4,0,0]);
s.tx("checkpoint","first");
assert.deepEqual(check('b = box(2,2,2,at=(8,0,1)) | group("g")'),[6,0,0]);
assert.deepEqual(check('group("g",["b"],pivot="center")'),[6,1,0]);
assert.equal(check('group("g",["a"],pivot="origin")'),undefined);
s.tx("rollback","first");
assert.deepEqual(check('a = a | move(1,0,0)'),[5,0,0]);
s.free();
console.log("PASS dynamic bounds, override, clear and transaction restore");
