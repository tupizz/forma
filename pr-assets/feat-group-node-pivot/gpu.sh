#!/bin/bash
# Run beside gpu.rs, with SCULTA pointing to the patched source tree.
set -eu
mkdir -p gpu-proof/src
cp gpu.rs gpu-proof/src/main.rs
cd gpu-proof
printf '[package]\nname="pivot-proof"\nversion="0.1.0"\nedition="2021"\n[dependencies]\nsculta-core={path="%s/crates/sculta-core"}\nsculta-lang={path="%s/crates/sculta-lang"}\n' "$SCULTA" "$SCULTA" > Cargo.toml
cargo run
python3 ../gpu.py
node ../validate.cjs named.glb gpu.glb separate.glb > validation.json
