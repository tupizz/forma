#!/bin/bash
# Usage: repro-lint.sh <sculta command...>
# Writes the six smallest scripts to a temporary folder and runs `sculta lint` on each.
# Paths are shown as <tmp>; the long `contacts:` line is cut to 160 characters.
set -u
[ $# -ge 1 ] || { echo "usage: $0 <sculta command...>" >&2; exit 2; }
CMD=("$@")
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
here=$(cd "$(dirname "$0")" && pwd)
for c in scatter reveal cove drawers carton roof at-points pattern; do cp "$here/$c.sculta" "$T/"; done
lint() { # args after `lint`
  echo "\$ sculta lint $*" | sed "s#$T#<tmp>#g"
  "${CMD[@]}" lint "$@" 2>&1 | sed "s#$T#<tmp>#g" | cut -c1-160
  echo "exit=${PIPESTATUS[0]}"
  echo
}
for c in scatter reveal cove drawers carton roof at-points pattern; do lint "$T/$c.sculta"; done
lint --contact-tolerance 0.001 "$T/reveal.sculta"
