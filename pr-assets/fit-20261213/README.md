# Sculta fit and GLB import evidence

Check the download with `shasum -a 256 -c SHA256SUMS` in the extracted directory.
Run `python3 volumes.py` to audit saved Blender measurements.
Both fixes are independent.
Logs replace machine-specific directories with generic paths.

## Source and environment

All branches start at [ad920b89](https://github.com/wrong-nebula/sculta/commit/ad920b892b0e4db71b7876c4367418a1d02ffeca).
The measurement build is `eb4fcdb632c08ecf8c4736b2fe11afa56be4569e` and the independent GLB diagnostic build is `03998ce929a221ca015ae261660d04449ae97491`.
The two cumulative patches apply separately to the same base.
The starting containment patch `aba5e80e` and the rejected diagonal-only scale `48c10dcd` are historical checkpoints.
Do not stack their patches with `strip.patch`.

Local measurements used macOS arm64, Blender 5.2.1 LTS, Rust 1.100.1, Binaryen 134, Node 22.24.0, gltf-validator 2.0.0-dev.3.10, Python 3.12.13, NumPy 2.5.5 and tiktoken 0.14.0.
Use the same tools for byte comparisons.
Other platforms can produce different floating-point results and file sizes.
Set `SCULTA` to the absolute path of a clone containing the base commit, `BLENDER` to the Blender executable and `PY` to Python.
Set `NODE_PATH` to a node_modules directory containing gltf-validator.
Run from this kit.

```bash
export RUSTUP_TOOLCHAIN=1.100.1
export CARGO_BUILD_JOBS=10
export PYTHONDONTWRITEBYTECODE=1
export KIT="$PWD" TMP_BUILD="$(mktemp -d)"
unset CARGO_TARGET_DIR
for name in base strip morph; do
  mkdir "$TMP_BUILD/$name"
  git -C "$SCULTA" archive "$(cat base.sha)" | tar -x -C "$TMP_BUILD/$name"
  if [ "$name" != base ]; then
    (cd "$TMP_BUILD/$name" && git apply "$KIT/$name.patch")
  fi
  (cd "$TMP_BUILD/$name" && cargo build --locked --release -p sculta-cli -p sculta-mcp)
done
export BASE="$TMP_BUILD/base/target/release/sculta" STRIP="$TMP_BUILD/strip/target/release/sculta" MORPH="$TMP_BUILD/morph/target/release/sculta"
bash replay.sh "$TMP_BUILD/recheck" "$BASE" "$STRIP" "$MORPH"
```

The [quick replay](replay.sh) uses the real saved inputs, reruns the CLI, checks 450 cases per geometry revision and compares the outputs with the recorded manifests.
Every model runs under `--strict --scene`.
The geometry conditions use direct script dimensions, axial clearances and independent rigid transforms.
Sculta's two argument orders and the lint graph must both be correct for a pass.
NearGap and Disjoint both count as non-contact for a positive gap.
An intended contact in a GLB is compared to the source design even if sub-nanometre drift occurred.

## From scratch with Blender

These commands write to the fresh replay directory.
Regenerating inputs may change metadata when using another build of Blender.
The Blender scene object named Scanner moves 35 mm in X.
Bounds checks allow 0.01 mm after accounting for that edit.
The gate's unextended face is 45 mm from the package.
Each 10 mm advance beyond the package plane intersects a cross-section of 100 × 110 mm.
The script checks the evaluated Blender shape using the Exact Boolean modifier in world space.

```bash
cd "$TMP_BUILD/recheck"
cp "$KIT"/{line,pose_bake,audit,section,exchange,volumes}.py .
"$BLENDER" -b --factory-startup --threads 4 --python-exit-code 1 --python line.py -- "$PWD/inputs"
"$PY" experiment.py . "$BASE" main
"$PY" experiment.py . "$STRIP" strip
"$PY" experiment.py . "$MORPH" morph
"$BLENDER" -b --factory-startup --threads 4 --python-exit-code 1 --python audit.py -- "$PWD"
"$BLENDER" -b --factory-startup --threads 4 --python-exit-code 1 --python section.py -- "$PWD"
"$PY" volumes.py
"$PY" exchange.py "$BASE" "$STRIP" "$BLENDER"
node validate.cjs exchange/*.glb
cd "$KIT"
```

Use `"$BLENDER" -b --factory-startup --python-exit-code 1 --python pose_bake.py -- inputs/hero.glb "$TMP_BUILD/frozen.glb"` for one measurement copy.
An optional final integer selects a scene frame.
Only the default shape-key state was tested.
The three section images keep the heights of both objects and offset the orange cut face towards the camera by 0.01 mm.
The volume check uses full solids.
For the gate images the package is translucent to expose the gate.
The frozen input is a workaround, independent of the warning.
The first GLB can already contain a positive sub-2 nm gap at an intended contact.
See exchange/outcomes.json for classifications before and after Blender.
The timing samples in bench.json are paired process measurements on one host.
The ci-strip and ci-morph directories contain the commands, exits, test logs, binary sizes and compact token counts.
