# Perspective previews in Sculta

Move the camera along a rail, down an archive aisle and past two painted scales.
Open `expected/compare.html` after extracting `replay.zip`.
The viewer embeds the original PNGs and works without a server.
The rail and aisle test which surface is visible.
The other views measure the position of a colour transition.

## Source and environment

| Build | Commit | Role |
| --- | --- | --- |
| Main | `b9ae41ef1a0a04f1d80069e1bada376188f28af6` | Failing rail |
| Depth | `83dc13ba4dd19fe459a62d519d3144976afdb744` | Corrected depth and failing paint |
| Paint | `0bbef1b8f3e423305d10175a263a47756d2d8684` | Depth plus colour correction |
| Compact layout | `efa7712948c2fc83b28db1a460bc6e6460d56ba1` | Separate PR #476, tested in a local merge |

The measurements use macOS arm64, Rust 1.100.1, Binaryen 134, Node 22, Python 3.12, NumPy 2.5.5, Pillow 13 and Blender 5.2.1 on CPU.
Builds use the same lockfile.
The two incremental patches reproduce the tested sources from the public main commit.
Apply `depth.patch` first, then `paint.patch`.
Each full patch includes its regression.
The separate test patches are for reproducing failures on the two respective parents.

## Replay

Run from the extracted directory.
Use absolute paths and choose a build folder that does not exist.
The checkout must contain the pinned main commit.
The script extracts three source archives and leaves the checkout unchanged.

```bash
shasum -a 256 -c SHA256SUMS
work=$(mktemp -d)
uv venv --python 3.12 "$work/venv"
export PY="$work/venv/bin/python"
uv pip install --python "$PY" numpy==2.5.5 pillow==13.0.0
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
export RUSTUP_TOOLCHAIN=1.100.1
bash build.sh /absolute/path/to/sculta "$work/build"
```

With existing release executables, skip the compilation and run the following commands instead.
The optional fifth argument to `run.sh` takes the release CLI from the local merge of the paint head and #476.

```bash
bash run.sh "$work/results" "$MAIN" "$DEPTH" "$PAINT"
"$PY" view.py "$work/results"
```

For the Rust regressions, copy a clean main archive, apply `depth-test.patch` alone and run the first test.
In a fresh copy, apply `depth.patch` followed by `paint-test.patch` and run the second.
Both should fail.
The same tests should pass on the full paint build.

```bash
cargo test --locked -p sculta-core --lib perspective_keeps_the_nearer_rail
cargo test --locked -p sculta-core --lib perspective_paint_midpoint
```

## Reading the results

- `rail.py` checks the centres of 50 × 30 pixels against the two boxes using independent camera rays.
  Only the target length changes.
  The wall-only control should contain no green pixels.
  Cycles constructs the two boxes independently, uses a 0.5 mm near plane and tests visibility with emission.
- `matrix.py` covers 64 frames with different scales, clearances, camera angles, resolutions, sides and ordering.
  `floor.py` checks the 996 boxes in the archive by intersecting pixel rays with their bounds.
  Interior pixels have eight neighbours hitting the same face.
  The fourth and sixth values after the frame name count the orange interior samples on main and depth.
- `walk.py` covers six positions, four target lengths and four scene variants.
  The white marks surround Y = 4.25 m.
  All eight sampled rows must contain the scale.
  The mean red fraction must cross 50% once within 100 mm of the midpoint, with a mean absolute fraction error of at most 0.02.
  `main`, `depth` and `combo` mean the three builds above.
  `compact` is the optional local merge.
  `reimport.py` repeats the 24 backed views after one and two GLB imports.
- The 8 m wall in `rampa/` has a midpoint at Y = 5.8 m.
  `before` uses depth and `after` uses paint.
  The 6 m lift in `travel.py` has a midpoint at Z = 4 m.
  Its output directories `main` and `fixed` refer to depth and paint.
  These two tests use the same 100 mm and 0.02 limits.
  Cycles reads the exported GLBs and displays corner colours through emission.
  Compare position and visibility, since lighting, background and edge treatment differ.
- `controls.py` includes smooth shading, uniform paint, partial opacity, front-facing and clipped surfaces and an orthographic camera.
  `stripe.py` and `occlusion.py` cover the earlier clipped-colour and hidden-edge fixes.
- Run `cd arithmetic && "$PY" numeric.py` to check the depth inversion from two recorded projected triangles.
  These two diagnostic trace lines came from the original investigation at `e1b9028`.
  The uninstrumented tests above use the newer pinned commits.

## Local checks and limits

The two files named `checks.txt` include the original failures, passing regressions, workflow commands, Rust output and additional checks.
Machine-specific paths are abbreviated.
Run `python mcp_tools.py /absolute/path/to/sculta-mcp tools` with tiktoken 0.14.0 for the compact tool count.
Use `node validate.cjs` followed by the GLB paths with gltf-validator 2.0.0-dev.3.10 available to Node.
For an optional paired timing run, use `"$PY" time_cli.py "$work/results" "$MAIN" "$DEPTH" "$PAINT"` on an idle Mac.
The script includes launch, parsing, strict validation and PNG output.
It alternates which executable runs first and records peak resident memory for each child process.
Times and binary sizes depend on the host.
Image comparisons across machines should use the physical checks, since PNG metadata and low-order pixel values can change.
Neither correction addresses outline leakage through thin sheets, per-vertex opacity or colour management.
