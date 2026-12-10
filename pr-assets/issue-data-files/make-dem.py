# Writes relief.asc: a 65 x 65 ESRI ASCII grid, 0.5 units per cell, from the same formula as relief-sheet.sculta.
import math
n, cell = 65, 0.5
def h(i, j):
    x, y = i * cell, j * cell
    return 3 + 1.5 * math.sin(x * 0.4) * math.cos(y * 0.35) + 6 / (1 + ((x - 16) ** 2 + (y - 16) ** 2) / 30)
rows = [" ".join(f"{h(i, j):.4f}" for i in range(n)) for j in reversed(range(n))]  # north row first
open("relief.asc", "w").write(f"ncols {n}\nnrows {n}\nxllcorner 0\nyllcorner 0\ncellsize {cell}\nNODATA_value -9999\n" + "\n".join(rows) + "\n")
