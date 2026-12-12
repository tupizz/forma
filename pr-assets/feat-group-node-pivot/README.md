# Replay the group pivot checks

Use separate source folders for upstream `2e93b4429b7528057ef5319ae871569ea9100738` and the change `c8203708be1231fc14dd305d8bd7ee2ce4455d41`.
Set `UPSTREAM` and `SCULTA` to their absolute paths and `BLENDER` to the Blender executable.
Run in a fresh copy of this evidence folder.
The scripts create local outputs in `out/` and `gpu-proof/`.
Use a checkout with the WASM target, Binaryen, Node, Python and uv available.

```sh
export UPSTREAM SCULTA BLENDER
export RUSTUP_TOOLCHAIN=1.100.1 CARGO_BUILD_JOBS=2
for dir in "$UPSTREAM" "$SCULTA"; do
  (cd "$dir" &&
    cargo build --locked --release -p sculta-cli -p sculta-mcp &&
    npm run build:wasm &&
    wc -c target/release/sculta target/release/sculta-mcp wasm/sculta.wasm)
done
export BASE="$UPSTREAM/target/release/sculta" HEAD="$SCULTA/target/release/sculta"
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
bash replay.sh
"$BLENDER" -b --factory-startup -t 2 --python-exit-code 1 -P axes.py
node parity.mjs
bash gpu.sh
uv run --python 3.12 --with tiktoken python mcp_tools.py "$UPSTREAM/target/release/sculta-mcp" out/before
uv run --python 3.12 --with tiktoken python mcp_tools.py "$SCULTA/target/release/sculta-mcp" out/after
```

The WASM build writes the packaged binary in each scratch checkout.
On macOS use Rust from rustup on PATH, with both DYLD_LIBRARY_PATH and DYLD_FALLBACK_LIBRARY_PATH set to the toolchain's sysroot lib directory inside the build shell.
The measurements used Apple silicon, Rust 1.100.1, wasm-opt 134, Node 22.14.0 for smoke tests, Blender 5.2.1, Pillow 13.0.0 and tiktoken 0.14.0.
The upstream WASM build used Node 24.13.0 as the npm launcher and produced identical optimized bytes when rerun under Node 22.14.0.
Both optimized files matched independent wasm-opt runs.
The standalone GPU reader uses a temporary Cargo package with path dependencies and its own build directory.
The repository tests use the repository lockfile.

## Inputs and checks

- `monitor.sculta` is the issue fixture.
  `base.sculta` changes one group call.
  The third view uses Blender cubes placed from dimensions and bottom offsets without loading either GLB.
- `kit24.glb` is a Blender export of a three-bay corridor.
  `corridor.sculta` loads it and `bay.sculta` supplies the known world point on the existing path.
  All 37 names and direct parents are compared before isolating Bay1 for the picture.
  The yellow circle marks the projected sign centre.
  The source has a root yaw, so a local Z turn tests pivot placement while a local X turn exposes the remaining frame difference.
- `hinge.sculta` uses millimetres, a translated frame and an off-centre hinge.
  The orange handle moves with the leaf.
- `verify.py` compares both directions of nearest world vertex distances per mesh, ignoring vertex order and duplicate seam vertices.
  It checks origins and centres separately with a 0.00001 m tolerance.
  This does not compare topology or materials.
  Blender adds studio colours and a fixed orange ring at the original stand location after the geometry check.
  The camera, light, scale and samples are fixed per case.
  `plates.py` labels the renders.
- `parity.mjs` loads the GLB into WASM with insertAsset because the npm CLI sandbox cannot read it directly.
  It checks native byte parity and exercises checkpoint, later members, changing the mode, clearing it and rolling back.
- `gpu.rs` builds two rows plus a singleton.
  `gpu.py` reads the GLB binary offsets directly and checks the reconstructed translations.
  Khronos reports the instancing extension as unsupported, so its results alone cannot establish correctness.
- `exports.sha256` lists the measured GLBs by basename.
  Repeat determinism is checked within each build.
  The release profile strips symbols and the MCP count uses compact JSON of the tools array.
