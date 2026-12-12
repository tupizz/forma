#!/bin/bash
# BASE is the CLI with #567. HEAD adds imported group frames.
set -euo pipefail
: "${BASE:?path to pivot sculta}" "${HEAD:?path to candidate sculta}"
export BASE HEAD
mkdir -p out
python3 export.py
python3 mixed.py
python3 negative.py
if [[ -n "${MCP:-}" ]]; then python3 native.py; fi
if [[ -n "${SCULTA:-}" ]]; then node parity.mjs; fi
if [[ -n "${BLENDER:-}" ]]; then
  for test in verify compare large; do
    "$BLENDER" -b --factory-startup -t 3 --python-exit-code 1 -P "$test.py"
  done
fi
if [[ -n "${VALIDATE:-}" ]]; then node validate.cjs *.glb out/*.glb > out/validation.json; fi
