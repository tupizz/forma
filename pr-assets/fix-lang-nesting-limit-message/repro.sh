#!/bin/bash
# Nesting depth one sculta build accepts, for parentheses, brackets, calls and unary minus.
# usage: ./repro.sh <sculta binary>
set -uo pipefail
B=$1; T=$(mktemp -d)
for kind in paren bracket call minus; do
  for n in 63 64; do
    case $kind in
      paren)   python3 -c "print('x = ' + '('*$n + '1' + ')'*$n)" ;;
      bracket) python3 -c "print('x = ' + '['*$n + '1' + ']'*$n)" ;;
      call)    python3 -c "print('x = ' + 'abs('*$n + '1' + ')'*$n)" ;;
      minus)   python3 -c "print('x = ' + '-'*(2*$n) + '1')" ;;
    esac > "$T/s.sculta"
    [ $kind = minus ] && label="$((2*n)) unary minus signs" || label="$n levels of $kind"
    echo "\$ sculta eval   # $label"; "$B" eval "$T/s.sculta" 2>&1 | sed -E 's/\[[0-9.]+ms\]/[t]/' | head -1
  done
done
rm -rf "$T"
