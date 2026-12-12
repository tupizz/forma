from pathlib import Path
exec(Path("verify.py").read_text().split("for name,src,g,part in")[0])
parents,frames,expected=sample("hall.glb","Row21")
assert len(parents)==1001 and len(frames)==521
for tag in ['main','default','frames']:
    tree2,f,v=sample(out/("hall-"+tag+".glb"),"Row21")
    assert tree2==parents
    errors={k:compare(expected[k],v[k]) for k in expected}
    maxima={k:max(x.values()) for k,x in errors.items()}
    print(tag,maxima,flush=True)
    metrics[tag]=dict(errors=errors,max_m=maxima)
metrics["tolerance_m"]=5e-5 # 120 m hall, single precision
(out/"hall.json").write_text(json.dumps(metrics,indent=2))
for tag in ['main','default','frames']:
    assert metrics[tag]['max_m']['rest']<5e-5
assert max(metrics["frames"]["max_m"].values())<5e-5
