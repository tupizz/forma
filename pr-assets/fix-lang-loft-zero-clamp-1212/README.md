# Square to octagon, 42 mm tall

Use two clean checkouts, each with its own target directory.
Run these commands in each checkout with the path to this directory in EVIDENCE.
Use Rust 1.100.1, the wasm32-unknown-unknown target, Binaryen 134, Node 22, Python 3.12 and uv.
The first checkout stays at 2e93b4429b7528057ef5319ae871569ea9100738.
The second uses f4b2361b1b3e5df3987f3e677d421b559a837597 or the same base with `git apply "$EVIDENCE/loft.patch"`.

```sh
export CARGO_BUILD_JOBS=2 CARGO_TARGET_DIR="$PWD/target"
# macOS
export DYLD_LIBRARY_PATH="$(rustc --print sysroot)/lib"
export DYLD_FALLBACK_LIBRARY_PATH="$DYLD_LIBRARY_PATH"
cargo build --locked --release -p sculta-cli -p sculta-mcp
npm run build:wasm && npm test
wc -c target/release/sculta target/release/sculta-mcp wasm/sculta.wasm
uv run --with tiktoken==0.14.0 python "$EVIDENCE/mcp_tools.py" target/release/sculta-mcp list
```

Cargo strips symbols in the release profile.
The npm script runs wasm-opt, and the build log includes a second optimization and byte comparison.
Count the compact JSON tools array with o200k_base.
The full response includes the JSON-RPC envelope.

Run this test on the patched checkout and on the base with only `test-first.patch` applied.
Expect the base to fail with the vertex count error and the fix to pass.

```sh
cargo test --locked --release -p sculta-lang --test validation pipe_clamps_zero_loft_segments_without_enabling_exact_mode
```

Run from the evidence directory with Blender 5.2.1 on PATH or set BLENDER to its executable.
The script makes a new output directory and installs the validator there.

```sh
bash replay.sh "$BASE/target/release/sculta" "$FIXED/target/release/sculta"
```

The matrix tests each input on both builds and repeats successful exports.
Main at zero must fail without a file.
The independent target uses square corners and edge midpoints below the supplied octagon.
All three models use metres at scene scale 1.
Blue spheres mark the eight base positions and gold marks the upper ring in the second view only.
Markers are absent from the GLBs and measurements.
Each measurement welds a copy at 1e-9 m to check geometric connectivity across split normals.
The triangle indices in measurements.json refer to base positions 0–7 and upper positions 8–15 in render.py.
Four nonplanar sides use a different diagonal in Blender's quad target.
The two Sculta GLBs are the byte comparison.

To run the remaining local CI checks on the patched checkout use the commands at the start of each section of ci.log.
The full workflow is in .github/workflows/ci.yml at the base revision.
