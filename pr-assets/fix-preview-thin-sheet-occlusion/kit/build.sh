#!/usr/bin/env bash
# Local sources only. No branches or worktrees created.
set -euo pipefail
kit=$(cd "$(dirname "$0")" && pwd)
repo=$1
out=$2
base=ad920b892b0e4db71b7876c4367418a1d02ffeca
perf=efa7712948c2fc83b28db1a460bc6e6460d56ba1
[[ "$repo" = /* && "$out" = /* && ! -e "$out" ]]
unset CARGO_TARGET_DIR GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
extract() {
    mkdir -p "$out/$1"
    git -C "$repo" archive "$2" | tar -x -C "$out/$1"
}
build() {
    (cd "$out/$1" && cargo build --locked --release -p sculta-cli -p sculta-mcp)
}
extract base "$base"
extract fixed "$base"
(cd "$out/fixed" && git apply "$kit/fix.patch")
if [[ "${3:-}" == "--with-476" ]];then
    tree=$(git -C "$repo" merge-tree --write-tree "$base" "$perf")
    extract joint "$tree"
    (cd "$out/joint" && git apply "$kit/over-476.patch")
fi
if [[ "${EXTRACT_ONLY:-0}" == 1 ]];then exit 0; fi
build base
build fixed
if [[ -d "$out/joint" ]];then build joint;fi
