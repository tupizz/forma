#!/bin/bash
# The accepted list after an unknown function, and the names it repeats, for one sculta build.
# usage: ./repro.sh <sculta binary>
echo '$ echo "p = boxx(1, 1, 1)" | sculta eval -'
out=$(echo 'p = boxx(1, 1, 1)' | "$1" eval - 2>&1); echo "$out"
list=${out#*accepted: }
echo "entries: $(echo "$list" | tr ',' '\n' | wc -l | tr -d ' '), names: $(echo "$list" | tr ',' '\n' | sed 's/^ //' | sort -u | wc -l | tr -d ' ')"
echo "repeated: $(echo "$list" | tr ',' '\n' | sed 's/^ //' | sort | uniq -d | tr '\n' ' ')"
