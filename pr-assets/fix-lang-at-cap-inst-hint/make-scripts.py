# Writes tiles-at.sculta and tiles-inst.sculta: the same 513 tile positions (27 x 19),
# once as a primitive's at= and once with inst(). Run: python3 make-scripts.py
pts = ", ".join(f"({x * 0.5}, {y * 0.5}, 0)" for y in range(19) for x in range(27))
mat = 'mat("tile", color=(0.80, 0.45, 0.30))'
with open("tiles-at.sculta", "w") as f:
    f.write(f"floor = box(0.46, 0.46, 0.04, at=[{pts}]) | {mat}\n")
with open("tiles-inst.sculta", "w") as f:
    f.write(f'floor = inst(box(0.46, 0.46, 0.04) | {mat}, at=[{pts}], name="tile")\n')
