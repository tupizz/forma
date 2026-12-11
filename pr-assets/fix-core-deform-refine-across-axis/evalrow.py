import json, sys
src = sys.argv[1]
try:
    d = json.load(sys.stdin)
except Exception:
    print(src, "NOJSON")
    sys.exit()
g = d["parts"]["g"]
print("%-72s ok=%s wt=%s nm=%d deg=%d vol=%.3f tris=%d" % (src[:72], d["ok"], g["watertight"], g["non_manifold_edges"], g["degenerate_faces"], g["volume"], g["tris"]))
