# Replay the thin sheet comparison

Base `ad920b892b0e4db71b7876c4367418a1d02ffeca` and local fix `94d91f6854cd78ca91dae2a927c7be384c984771` both identify Sculta 0.4.6.
The included patch reproduces the fix without access to the local branch.
The optional compact-layout control uses PR #476 at `efa7712948c2fc83b28db1a460bc6e6460d56ba1`.
Use absolute paths to a Sculta repository with the base commit and to a fresh scratch directory.
These commands export plain files and leave the checkout alone.

## Environment

The recorded runs used macOS 27.2.1 arm64, Rust 1.100.1, Node 22.24.0, Binaryen 134 and Blender 5.2.1 LTS in background mode.
Use Python 3.12 with NumPy 2.5.5, Pillow 13.0.0 and tiktoken 0.14.0.
The full checks also need Clippy, the wasm32-unknown-unknown target, uv with cadquery-ocp and npm.
The normal proof uses only the Sculta CLI, Python with NumPy and Pillow, and Blender.

```sh
cd /absolute/path/to/kit
export R=/absolute/path/to/sculta
export PY=/absolute/path/to/python3
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
export RUSTUP_TOOLCHAIN=1.100.1
tmp=$(mktemp -d)
bash build.sh "$R" "$tmp/build"
before="$tmp/build/base/target/release/sculta"
after="$tmp/build/fixed/target/release/sculta"
bash replay.sh "$tmp/results" "$before" "$after"
"$PY" boundary.py "$tmp/results/base" "$tmp/results/fixed" > "$tmp/boundary.log"
"$PY" bench.py "$tmp/results" "$before" "$after" 32 "$tmp/timing.json"
```

For the #476 control, append `--with-476` to build.sh and pass `"$tmp/build/joint/target/release/sculta"` as the fourth argument to replay.sh.
The joint patch applies to the tree from `git merge-tree --write-tree` of the base and the specified PR head.
The direct merge of the two feature branches has two conflicts in render.rs.
Do not apply both patches to the same tree.
The replay verifies the cabinet, orthographic controls, transparent control, folds, seams, apertures, moving shutter, shared diagonals and earlier camera regressions.
It uses three closed and two exposed Cycles reference views, plus Blender ray queries and a 128-sample aperture measurement.
Passing the optical check does not imply identical rendering styles.

## Regression and budget checks

Run the three initial tests on an unmodified source export after applying the tests alone.
They must fail on the pinned base.
The fourth test on the PR branch catches a pinhole in an intermediate attempted fix.
The release workflow excludes one long fuzz test.

```sh
mkdir "$tmp/red"
git -C "$R" archive ad920b892b0e4db71b7876c4367418a1d02ffeca | tar -x -C "$tmp/red"
kit=$PWD
(cd "$tmp/red" && git apply "$kit/all-tests.patch" && cargo test --locked -p sculta-core --lib sheet_)
(cd "$tmp/build/fixed" && cargo test --locked --release -p sculta-core --lib sheet_)
for variant in base fixed
do
  dir="$tmp/build/$variant"
  wc -c "$dir/target/release/sculta" "$dir/target/release/sculta-mcp"
  (cd "$dir" && npm run build:wasm && npm test && wc -c wasm/sculta.wasm)
  "$PY" mcp_tools.py "$dir/target/release/sculta-mcp" "$tmp/$variant"
done
```

To reproduce the isolated full run when the local commit is available, use `bash ci.sh "$R" 94d91f6854cd78ca91dae2a927c7be384c984771 "$tmp/verify" "$tmp/logs"`.
The individual commands also appear in ci.sh for a patched export.
The path guard reads an isolated Git index.
The WASM comparison rebuilds the optimized file separately because npm permits a skipped optimization.
The clock includes CLI startup, script processing and writing the PNG.
Two warm-ups precede 32 pairs per case in alternating order.
Each case checks the PNG hash and collects macOS wait4 peak resident bytes.
The bootstrap estimates paired differences in milliseconds.
The time data are machine-specific.
