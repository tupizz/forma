# Perspective visibility of feature edges

The measured base is `e1b9028e6c0f68a4527ec23b209771baeee35f78` in [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta).
The submitted change is `ef7b5586ca5a1d0fa96c26a2df2bde3780053645`.
Use the independent [replay archive](./replay.zip) for the scripts, cameras, source scenes, Rust patches, controls and local test logs.
After unpacking, start in the directory containing `replay.sh`.
On macOS, run `shasum -a 256 -c SHA256SUMS` before regenerating any files.

## Compare two executables

These commands assume Python 3.12 with Pillow 13.0.0 and NumPy 2.5.5.
The second build should include only the change under test.
The shell example uses a local checkout in `$REPO` that contains the base.
Both copies are temporary snapshots outside the repository.

```bash
export KIT="$PWD"
export REPO=/path/to/sculta
export RUSTUP_TOOLCHAIN=1.100.1
WORK=$(mktemp -d)
for rev in base fixed; do
  mkdir "$WORK/$rev"
  git -C "$REPO" archive e1b9028e6c0f68a4527ec23b209771baeee35f78 | tar -x -C "$WORK/$rev"
  (
    cd "$WORK/$rev"
    if test "$rev" = fixed; then patch -p1 < "$KIT/change.patch"; fi
    cargo build --locked --release -p sculta-cli -p sculta-mcp
  )
done
export BASE="$WORK/base/target/release/sculta"
export FIX="$WORK/fixed/target/release/sculta"
python3.12 occlusion.py "$BASE" "$WORK/before" --check
python3.12 occlusion.py "$FIX" "$WORK/after" --check
```

The original executable should exit 1 on the visibility or colour assertion.
The patched executable should exit 0.
A separate folder for each run keeps earlier results intact.

## Full replay

```bash
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
bash replay.sh "$WORK/full"
```

I used Blender 5.2.1 LTS on an Apple M5 Max.
The scripts compare decoded pixels within the same renderer.
The independent Cycles controls use emission to show visibility or imported attributes.
Shading and tone mapping differ between the renderers.
Run the timing checks without other compilers running.
They include CLI startup, scene evaluation, rendering, PNG compression and file output.
A single host cannot predict performance on other machines.

## Rust regression

Apply the test alone to an untouched copy of the base to see it fail.
The complete patch already includes its test.

```bash
(
  cd "$WORK/base"
  patch -p0 < "$KIT/test.diff"
  cargo test --locked -p sculta-core --lib opaque_wall_hides_edges_even_with_an_offscreen_box_at_the_eye
)
(
  cd "$WORK/fixed"
  cargo test --locked -p sculta-core --lib opaque_wall_hides_edges_even_with_an_offscreen_box_at_the_eye
)
```

## Build checks

The replay package includes the local logs, with personal paths removed.
Each release verification used the seven crates and the single fuzz exclusion from the pinned CI workflow.
The test count refers to this one change on its measured base.
The optimized WASM build used the wasm32-unknown-unknown target, Node 22 and Binaryen 134.
To repeat the size checks, run these commands in each build directory.

```bash
npm run build:wasm && npm test
wc -c target/release/sculta target/release/sculta-mcp wasm/sculta.wasm
uv run --with tiktoken python "$KIT/mcp_tools.py" target/release/sculta-mcp "$WORK/$(basename "$PWD")-tokens"
```

## Read the controls

Use `PERF=0 bash replay.sh "$WORK/another-run"` to skip timing.
The measurements use 32 timed pairs after four warm-up pairs and eight extra pairs for peak resident memory.
The additional half-wall, off-axis, oblique and thin-part controls compare the same camera on both executables.
The matching planetarium orbit covers 24 distinct views.
Changes at the edges of oblique surfaces still need visual review.
The stress test includes a 1 mm opaque sheet with a box 1 cm behind it.
That case still shows rear edges.
The red overlays in the review plates indicate any changed RGB pixel.
