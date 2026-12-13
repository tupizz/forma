#!/usr/bin/env bash
# Arguments are the new report path, the two native binaries, and optionally a build with #476.
set -euo pipefail
dest=$1
base=$2
fixed=$3
joint=${4:-}
export PY=${PY:-python3}
export BLENDER=${BLENDER:-blender}
export PYTHONDONTWRITEBYTECODE=1
kit="$(cd "$(dirname "$0")" && pwd)"
cd "$kit"
[[ "$dest" == /* && ! -e "$dest" ]]
mkdir -p "$dest"
run() {
    local cli="$1" label="$2"
    [[ "$cli" == /* && -x "$cli" ]]
    bash geometry.sh "$cli" "$label" "$dest" >"$dest/$label.log"
    head -1 "$dest/$label.log"
    "$PY" occlusion.py "$cli" "$dest/$label-wall" --check >"$dest/$label-wall.log"
    "$PY" rail.py "$cli" "$dest/$label-rail" --check >"$dest/$label-rail.log"
    "$PY" stripe.py "$cli" "$dest/$label-stripe" --check >"$dest/$label-stripe.log"
    "$PY" matrix.py "$cli" "$dest/$label-matrix" >"$dest/$label-matrix.log"
    tail -1 "$dest/$label-matrix.log"
    mkdir -p "$dest/$label/archive"
    for cam in inputs/archive/f*.json;do
        file=${cam##*/}
        "$cli" render --strict --scene --camera "$cam" --out "$dest/$label/archive/${file%.json}.png" inputs/archive/scene.sculta > "$dest/$label/archive/${file%.json}.log" 2>&1
    done
}
rc=0
"$PY" red.py "$base" "$dest/red" >"$dest/red.log" 2>&1 || rc=$?
echo "$rc" >"$dest/red.exit"
[[ "$rc" -eq 1 && -f "$dest/red/counts.json" ]]
"$PY" red.py "$fixed" "$dest/green" >"$dest/green.log"
run "$base" base
run "$fixed" fixed
variants=("$base" "$fixed")
outputs=("$dest/base" "$dest/fixed")
if [[ -n "$joint" ]];then
    run "$joint" joint
    variants+=("$joint")
    outputs+=("$dest/joint")
fi
"$PY" floor.py "${outputs[@]}" >"$dest/floor.log"
tail -1 "$dest/floor.log"
"$PY" diagonal.py "$dest/diagonal" "${variants[@]}" >"$dest/diagonal.log"
tail -3 "$dest/diagonal.log"
"$PY" motion.py "$dest/motion" "${variants[@]}" >"$dest/motion.log"
grep 'closed' "$dest/motion.log"
(cd "$dest" && "$PY" "$kit/stress.py" "$base" "$fixed" >stress.log)
blender() {
    "$BLENDER" --background --factory-startup --threads 4 --python-exit-code 1 --python "$@"
}
blender "$kit/blender_motion.py" -- "$dest/motion" > "$dest/blender-motion.log" 2>&1
blender "$kit/rays.py" -- "$kit" > "$dest/blender-folds.log" 2>&1
blender "$kit/reference.py" -- "$dest/cab-base" "$dest/blender" > "$dest/cycles.log" 2>&1
blender "$kit/aperture.py" -- "$kit/originals" "$dest/aperture" > "$dest/cycles-aperture.log" 2>&1
"$PY" verify.py "$dest/aperture" > "$dest/slots.log"
"$PY" score.py "$dest" | tee "$dest/score.log"
