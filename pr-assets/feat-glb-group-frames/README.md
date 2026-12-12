# Turn a cabinet door on its original axes

The reference run used Blender 5.2.1 LTS, Python 3.12, Rust 1.100.1, Node 22.24.0 and Binaryen 134 on Apple Silicon.
The fixtures here are original test scenes.
The parent build includes [#567](https://github.com/wrong-nebula/sculta/pull/567) at `c8203708be1231fc14dd305d8bd7ee2ce4455d41`.
The candidate adds just the imported-frame commit on top of that parent.

## Rebuild the pinned trees

Run these commands from a copy of the Sculta repository with a recent Git.
They fetch the two revisions and export each tree into a fresh temporary directory without switching branches.
The candidate tree is the result of merging the PR head into the stated base.
Keep the environment variables in the same shell.

```bash
base=837361a985f43249777c91a2c88776344735c15d
head=a6a89558b6ea2890269debf1de8f95bd78e1cdde
git fetch https://github.com/wrong-nebula/sculta.git "$base"
git fetch https://github.com/tupizz/forma.git "$head"
before=$(git merge-tree --write-tree "$base" "$head^")
after=$(git merge-tree --write-tree "$base" "$head")
test "$before" = bf3488dc16ff498f3c0f3e3621f1a818bc40d101
test "$after" = 7692c379fde40054e837ae607277cee018611e6b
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
Set `MCP` for rollback checks and `SCULTA` for WASM comparisons after building the matching bundle.

```bash
export BLENDER="$(command -v blender)"
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
export VALIDATE=1
export MCP="$work/after/target/release/sculta-mcp"
(cd "$work/after" && npm run build:wasm)
export SCULTA="$work/after"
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
(cd "$work/before" && cargo test --locked -p sculta-lang --test audit_regressions load_scene_frames)
(cd "$work/after" && cargo test --locked -p sculta-lang --test audit_regressions load_scene_frames)
```

## Read the measurements

- `out/point.glb` uses the point override with the parent CLI.
- `out/cabinet-edit.glb` keeps the imported frame with its original origin.
- `out/mixed-second.glb` contains the result of loading and exporting the mixed case twice.
- `out/mixed.json` records the largest symmetric nearest-vertex distance in metres for each named mesh and the world matrices of its groups.
- `out/metrics.json` covers ordinary edits, hierarchy, millimetres and regrouping.
- `out/hall.json` checks the long hall against a 50 µm limit.
- `out/validation.json` records Khronos validator messages, including information and hints.

The independent reference edits HandleLeft, sets two group origins in Blender while keeping children fixed, then turns Left by −65° around its local Z.
The comparison checks the reference against a world-space rotation formula, then compares both directions of nearest-vertex distances.
`make.py` can regenerate the cabinet and hall inputs.
The rigid mode deliberately rejects scaled and ambiguous parents.
The negative cases must leave no unexpected GLB.
The optional WASM test needs the wasm32-unknown-unknown target and wasm-opt.

Run `python3 boundaries.py` in the same shell for six extra cabinet root transforms.
The CLI must preserve the 90-degree rotation and translation given as one rigid matrix.
It must reject a reflection, a singular scale, a synthetic shear, a path separator in a name and a parent carrying a mesh, leaving no output behind.
These temporary fixtures are separate from the 39-file validator run.

## Optional local delivery check

From the same folder after the export, run `python3 delivery/transport.py`, then `python3 delivery/pixels.py` with Pillow installed.
The first script serves six files on a temporary loopback port, uses curl to compare identity and three gzip levels, then opens the decoded gzip 6 bodies in Blender.
It rotates a parent by 12.5° about Y and a child by −37° about Z before resetting them.
The script also renders two separate 2 mm offset controls on the corridor floor.
The reference and candidate receive the same offset.
All file sizes exclude HTTP headers.
The test measures local transfer sizes and editability, with no external server or CDN.
