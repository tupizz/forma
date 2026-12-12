# Reopen a transparent shop window

The reference run used Blender 5.2.1 LTS, Python 3.12, Rust 1.100.1, Node 22.24.0 and Binaryen 134 on Apple Silicon.
The fixtures here are original test scenes.
The baseline is upstream `main` at the commit below.
The candidate adds the material change only.

## Rebuild the pinned trees

Run these commands from a copy of the Sculta repository with a recent Git.
They fetch the two revisions and export each tree into a fresh temporary directory without switching branches.
The candidate tree is the result of merging the PR head into the stated base.
Keep the environment variables in the same shell.

```bash
base=837361a985f43249777c91a2c88776344735c15d
head=3a7d0e6f238a878e9ad721a3db6886aba4714e5e
git fetch https://github.com/wrong-nebula/sculta.git "$base"
git fetch https://github.com/tupizz/forma.git "$head"
before=$(git rev-parse "$base^{tree}")
after=$(git merge-tree --write-tree "$base" "$head")
test "$before" = 8e83164632868c69fe30d5b9a9fb6aaec315b5be
test "$after" = cc782765ceecaf282fb90cadd21a9e3c8172711a
work=$(mktemp -d)
mkdir -p "$work/before" "$work/after"
git archive "$before" | tar -x -C "$work/before"
git archive "$after" | tar -x -C "$work/after"
for d in "$work/before" "$work/after"; do
  (cd "$d" && cargo build --locked --release -p sculta-cli -p sculta-mcp)
done
export BASE="$work/before/target/release/sculta"
export HEAD="$work/after/target/release/sculta"
```

## Run the comparison

Unzip the replay kit in an empty, writable directory and change to that directory.
The CLI checks run without Blender.
Set `BLENDER` for the renders and `VALIDATE` for Khronos validation.
The Python image comparison uses Pillow.

```bash
export BLENDER="$(command -v blender)"
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
export VALIDATE=1
bash replay.sh
```

If Blender is outside PATH, set `BLENDER` to the full executable path.
The release binaries and scripts read the supplied GLBs directly.
Use an unmodified extraction for each run.
An image or measured GLB from the results folder is never used to determine the expected pose or material.

## Check the regression in isolation

Apply only the test patch to a disposable copy of the baseline tree.
Both focused tests should fail on the baseline and pass on the candidate.

```bash
kit="$PWD"
(cd "$work/before" && git apply "$kit/test-only.patch")
(cd "$work/before" && cargo test --locked -p sculta-core --test regression_fixes glb_alpha)
(cd "$work/after" && cargo test --locked -p sculta-core --test regression_fixes glb_alpha)
```

## Read the measurements

The candidate must preserve BLEND on Glass, MASK with cutoff 0.62 on Leaf and OPAQUE on Sign.
The independent reference moves Leaf up 70 mm in Blender.
The second scene moves a carton decal 2 mm to the right.
The shared and reverse cases check seven bindings in both import orders.
The missing file in bad.sculta is deliberate.
The following export and the explicit rollback must each match the first shop export byte for byte.

- `image-errors.json` reports the mean absolute difference across all 8-bit RGB pixels relative to Blender.
- `validation.json` includes source scenes, wrong controls and fixed exports.
- `shop.py` and `atlas.py` are the fixture generators.
- `consumer/migration.md` shows the changes needed for exhaustive Rust literals and patterns.

## Repeated edits through MCP and WebAssembly

After the CLI comparison, run the following commands from the kit root.
The WASM build requires the wasm32-unknown-unknown target and wasm-opt.

```bash
(cd "$work/after" && npm run build:wasm)
python3 native.py "$work/after/target/release/sculta-mcp"
node sessions.mjs "$work/after"
python3 diff.py
node validate.cjs tx-*.glb wasm-*.glb > sessions-validation.json
```

Each session saves a checkpoint, tries an edit that fails, makes a successful edit and rolls back.
The exports must return to the original bytes within each target.
The cross-target shop comparison reports two small differences in the RGB factor of the first material.

## Rust consumers and large scenes

Use the same Rust toolchain that compiled the two clean release builds.
The script compiles example consumers against the existing release libraries, checks three expected compiler errors, verifies legacy JSON and exports the 480 signs and 576 books.

```bash
cd consumer
export BEFORE_RELEASE="$work/before/target/release"
export AFTER_RELEASE="$work/after/target/release"
bash check.sh
"$BLENDER" --background --factory-startup --python-exit-code 1 --python reopen.py
(cd timings && python3 combined.py)
```

The last command aggregates the saved pairs from the original performance study on `e0e763a` and `3a7d0e6`.
The refreshed builds reproduced all 14 output GLBs from that study byte for byte.
The timings come from the earlier builds.
The harness in bench.rs prepares each scene once, then times repeated exports on requests from stdin.
The two runs alternated order, with 72 pairs of timed batches per scene.
Small changes are sensitive to host load.
