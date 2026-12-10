#!/bin/bash
# Usage: repro-limits.sh <sculta command...>
# Writes each smallest script to a temporary folder, runs `sculta eval` on it and prints the output.
# Paths are shown as <tmp>.
set -u
[ $# -ge 1 ] || { echo "usage: $0 <sculta command...>" >&2; exit 2; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
case_() {
  local name=$1; shift
  echo "### $name"
  echo "\$ sculta eval $* <tmp>/$name.sculta" | sed 's/  / /'
  out=$("${CMD[@]}" eval "$@" "$T/$name.sculta" 2>&1); code=$?
  printf '%s\n' "$out" | sed "s#$T#<tmp>#g" | cut -c1-160
  echo "exit=$code"
  echo
}
CMD=("$@")

# 1. Placement list on a primitive: 512 pass, 513 fail; inst() takes 5,000.
python3 - "$T" <<'PY'
import sys
t = sys.argv[1]
for n in (512, 513):
    pts = ",".join(f"({i},0,0)" for i in range(n))
    open(f"{t}/placements-{n}.sculta", "w").write(f"p = box(0.5, 0.5, 0.5, at=[{pts}])\n")
pts = ",".join(f"({i},0,0)" for i in range(5000))
open(f"{t}/inst-5000.sculta", "w").write(f"p = inst(box(0.5, 0.5, 0.5), at=[{pts}], name=\"b\")\n")
PY
case_ placements-512
case_ placements-513
case_ inst-5000

# 2. One range: 512 passes, 513 fails.
echo 'xs = [i for i in range(512)]' > "$T/range-512.sculta"; case_ range-512
echo 'xs = [i for i in range(513)]' > "$T/range-513.sculta"; case_ range-513

# 3. All comprehension iterations in one script: 8192 passes, 8193 fails.
python3 - "$T" <<'PY'
import sys
t = sys.argv[1]
open(f"{t}/comprehension-8192.sculta", "w").write("".join(f"x{k} = [i for i in range(512)]\n" for k in range(16)))
open(f"{t}/comprehension-8193.sculta", "w").write("".join(f"x{k} = [i for i in range(512)]\n" for k in range(16)) + "y = [i for i in range(1)]\n")
PY
case_ comprehension-8192
case_ comprehension-8193

# 4. Macro calls in one script: 2048 pass, 2049 fail.
python3 - "$T" <<'PY'
import sys
t = sys.argv[1]
body = "def f(x) = x + 1\n" + "".join(f"x{k} = [f(i) for i in range(512)]\n" for k in range(4))
open(f"{t}/macro-calls-2048.sculta", "w").write(body)
open(f"{t}/macro-calls-2049.sculta", "w").write(body + "y = f(1)\n")
PY
case_ macro-calls-2048
case_ macro-calls-2049

# 5. Statements: 4096 pass, 4097 fail.
python3 - "$T" <<'PY'
import sys
t = sys.argv[1]
open(f"{t}/statements-4096.sculta", "w").write("x = 1\n" * 4096)
open(f"{t}/statements-4097.sculta", "w").write("x = 1\n" * 4097)
PY
case_ statements-4096
case_ statements-4097

# 6. Macro call depth: 16 nested calls pass, 17 fail.
python3 - "$T" <<'PY'
import sys
t = sys.argv[1]
def chain(n):
    lines = ["def m0(x) = x + 1"]
    lines += [f"def m{k}(x) = m{k-1}(x) + 1" for k in range(1, n)]
    lines.append(f"y = m{n-1}(0)")
    return "\n".join(lines) + "\n"
open(f"{t}/macro-depth-16.sculta", "w").write(chain(16))
open(f"{t}/macro-depth-17.sculta", "w").write(chain(17))
PY
case_ macro-depth-16
case_ macro-depth-17

# 7. Expression nesting: the message says 128, and 63 pairs of parentheses pass, 64 fail.
python3 - "$T" <<'PY'
import sys
t = sys.argv[1]
for n in (63, 64):
    open(f"{t}/nest-{n}.sculta", "w").write("x = " + "(" * n + "1" + ")" * n + "\n")
PY
for n in 63 64; do case_ nest-$n; done

# 8. Faces in one part: a 96 x 48 sphere has 4,608 faces; 43 copies pass, 44 copies (202,752 faces) fail.
# --no-strict keeps the run short; strict mode adds about 4 s to the 43-copy case and does not change the result.
echo 'p = sphere(1, segs=96, rings=48) | array(43, (3, 0, 0))' > "$T/faces-43.sculta"; case_ faces-43 --no-strict
echo 'p = sphere(1, segs=96, rings=48) | array(44, (3, 0, 0))' > "$T/faces-44.sculta"; case_ faces-44 --no-strict
