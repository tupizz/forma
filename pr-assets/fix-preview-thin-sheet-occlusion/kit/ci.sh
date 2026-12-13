#!/usr/bin/env bash
# Run from an isolated export of the revision. See README.md for prerequisites.
set -euo pipefail
kit="$(cd "$(dirname "$0")" && pwd)"
rev="$(git -C "$1" rev-parse "$2")"
repo="$(git -C "$1" rev-parse --absolute-git-dir)"
out="$3"
logs="$4"
: "${PY:=python3}"
[[ "$out" = /* && "$logs" = /* && ! -e "$out" ]]
mkdir -p "$out" "$logs"
git -C "$1" archive "$rev" | tar -x -C "$out"
cd "$out"
unset CARGO_TARGET_DIR
step() {
    name="$1"
    shift
    printf '%q ' "$@" > "$logs/$name.cmd"
    printf '\n' >> "$logs/$name.cmd"
    start=$SECONDS
    code=0
    "$@" >"$logs/$name.log" 2>&1 || code=$?
    echo "$code" >"$logs/$name.exit"
    echo "$name $code $((SECONDS-start))" | tee -a "$logs/steps"
    if [[ $code != 0 ]];then tail -25 "$logs/$name.log"; exit "$code"; fi
}
export GIT_DIR="$repo" GIT_WORK_TREE="$out" GIT_INDEX_FILE="$out.index"
git read-tree "$rev"
step paths python3 scripts/check_local_paths.py
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
step clippy cargo clippy --locked --workspace --all-targets --all-features -- -D warnings
step tests cargo test --locked --release -p sculta-core -p sculta-lang -p sculta-cli -p sculta-mcp -p sculta-server -p sculta-print -p sculta-cad -- --skip test_10000_fuzzed_modeling_operations_zero_crashes_zero_nans
step focused cargo test --locked --release -p sculta-core --lib sheet_
step cli cargo build --locked --release -p sculta-cli
step step uv run --python 3.12 --with cadquery-ocp python bench/verify_occt_step.py --suite
step native cargo build --locked --release -p sculta-cli -p sculta-mcp
step tools "$PY" "$kit/mcp_tools.py" target/release/sculta-mcp "$logs/fixed"
step wasm npm run build:wasm
step npm npm test
step opt wasm-opt -Oz --enable-simd --enable-bulk-memory --enable-sign-ext --enable-mutable-globals --enable-nontrapping-float-to-int target/wasm32-unknown-unknown/wasm-release/sculta_wasm.wasm -o "$out/rebuilt.wasm"
step compare cmp "$out/rebuilt.wasm" wasm/sculta.wasm
wc -c target/release/sculta target/release/sculta-mcp wasm/sculta.wasm | tee "$logs/sizes"
awk '/^test result:/{pass+=$4;f+=$6;skip+=$12} END{print "passed",pass,"failed",f,"filtered",skip}' "$logs/tests.log" | tee "$logs/totals"
