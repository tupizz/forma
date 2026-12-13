# Can you see through a closed door?

The module sits 10 mm behind a 1 mm door.
Each test adds it to the same cabinet without moving the camera.
The difference images compare the empty and loaded cabinet within each renderer.

[Download the complete replay](sculta-occlusion.zip) · [Build and run](kit/README.md) · [Scores](results/score.json) · [Recheck](RECHECK.txt)

The archive includes 2,096 PNGs, 12 GLBs, source scenes, cameras, scripts, raw measurements, host paths replaced with variables and a SHA-256 manifest.
The SHA-256 of the ZIP is `7cd284d174ddc6db686b7801471b81dac32da468e232461bc940f7f18b0371fc`.

## Cabinet inspection

### Front

| Base | Patch | Blender Cycles |
|:---:|:---:|:---:|
| ![Base in Front](results/cab-base/front/test.png) | ![Patch in Front](results/cab-fixed/front/test.png) | ![Blender Cycles in Front](results/blender/front-test.png) |

### Module difference

| Base | Patch |
|:---:|:---:|
| ![Base in Module difference](results/cab-base/front/delta.png) | ![Patch in Module difference](results/cab-fixed/front/delta.png) |

### 30°

| Base | Patch | Blender Cycles |
|:---:|:---:|:---:|
| ![Base in 30°](results/cab-base/yaw30/test.png) | ![Patch in 30°](results/cab-fixed/yaw30/test.png) | ![Blender Cycles in 30°](results/blender/yaw30-test.png) |

### 60°

| Base | Patch | Blender Cycles |
|:---:|:---:|:---:|
| ![Base in 60°](results/cab-base/yaw60/test.png) | ![Patch in 60°](results/cab-fixed/yaw60/test.png) | ![Blender Cycles in 60°](results/blender/yaw60-test.png) |

### Door removed

| Base | Patch | Blender Cycles |
|:---:|:---:|:---:|
| ![Base in Door removed](results/cab-base/open0/test.png) | ![Patch in Door removed](results/cab-fixed/open0/test.png) | ![Blender Cycles in Door removed](results/blender/open0-test.png) |

### Door removed at 30°

| Base | Patch | Blender Cycles |
|:---:|:---:|:---:|
| ![Base in Door removed at 30°](results/cab-base/open30/test.png) | ![Patch in Door removed at 30°](results/cab-fixed/open30/test.png) | ![Blender Cycles in Door removed at 30°](results/blender/open30-test.png) |

## Checks against overcorrection

Removing all outlines would also hide the part when the door opens and erase these surface details.

### Flush at 30°

| Base | Patch |
|:---:|:---:|
| ![Base in Flush at 30°](results/cab-base/flush30/test.png) | ![Patch in Flush at 30°](results/cab-fixed/flush30/test.png) |

### Steep crease

| Base | Patch |
|:---:|:---:|
| ![Base in Steep crease](results/limits-base/base-slope8.png) | ![Patch in Steep crease](results/limits-fixed/fixed-slope8.png) |

### 22 m seam

| Base | Patch |
|:---:|:---:|
| ![Base in 22 m seam](results/motion/long-22.0/base-loaded.png) | ![Patch in 22 m seam](results/motion/long-22.0/patch-loaded.png) |

### Shutter

| Base | Patch |
|:---:|:---:|
| ![Base in Shutter](results/motion/slide-0-05/base-loaded.png) | ![Patch in Shutter](results/motion/slide-0-05/patch-loaded.png) |

### Orthographic view

| Base | Patch |
|:---:|:---:|
| ![Base in Orthographic view](results/motion/ortho-0-covered/base-loaded.png) | ![Patch in Orthographic view](results/motion/ortho-0-covered/patch-loaded.png) |

### Aisle

| Base | Patch |
|:---:|:---:|
| ![Base in Aisle](results/base/archive/f03.png) | ![Patch in Aisle](results/fixed/archive/f03.png) |

## Costs and limits

On the 996-box aisle, two sets of 32 alternating pairs measured 26.2% and 28.2% more wall time.
All 5,858 interior stripe samples remained orange.
Along the boundary, 1,579 fewer samples met the colour threshold.
In 53 stripe rows, no orange sample remained.
A single stroke per pixel recovered those rows but erased an exposed line through a narrow slit.
That trial is excluded from the patch.

[Timing](timing.json) · [Repeat](replicate.json) · [Boundary values](logs/boundary) · [Rejected trial](trials/ink/ink.diff) · [Slit regression](logs/ink-test2)

## Reproduction records

[Environment](environment.txt) · [Test plan](failure-inventory.md) · [First failures](logs/red-complete) · [Shared diagonal failure](logs/red-diagonal) · [Four regressions passing](logs/ci/focused.log) · [Release tests](logs/ci/tests.log) · [CI exit codes](logs/ci/steps) · [Binary sizes](logs/ci/sizes)

The optional compact-index trial uses the separate [adaptation for #476](kit/over-476.patch).
It applies on top of the combined base and #476 tree and leaves the upstream branches alone.
The replay recorded 464 identical image pairs and [18 passing renderer tests](logs/joint-tests).
