"""Exploratory, stricter style goal. No new distant gaps and no lost folds or apertures."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
pairs=[list(map(int,s.split()[2:])) for s in (p/'boundary.log').read_text().splitlines() if s.startswith('delta f')]
rows=[int(s.split()[-1]) for s in (p/'limits.log').read_text().splitlines()]
assert len(pairs)==24 and len(rows)==10
print('Rows losing the last orange sample of a stripe',sum(v[-1] for v in pairs))
print('Fold and slot rows',rows)
assert all(v[-1]==0 for v in pairs) and min(rows[:6])>=155 and min(rows[6:])>=110
