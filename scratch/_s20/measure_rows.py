"""Measure the 1900 census line-number column against the printed row rules.

Why: the staged run kn1900-rel-line70 cropped y=1985..2027 and its reader
reported every control bisected by its own crop boundary. Before re-aiming,
establish which printed line number each cell actually belongs to, from the
form's own printed numerals, rather than from the pitch arithmetic that
produced the bad crop.
"""
import numpy as np
from PIL import Image

IMG = "deploy/main/media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
grey = np.asarray(Image.open(IMG).convert("L"))

top, bot = 1800, 2150
numerals = grey[top:bot, 158:196]          # printed line numbers only, no rule
dark = (numerals < 140).sum(axis=1)

bands = []
start = None
for i, v in enumerate(dark):
    if v >= 2 and start is None:
        start = i
    elif v < 2 and start is not None:
        if i - start > 5:
            bands.append((top + start, top + i - 1))
        start = None

print("printed numeral bands (native y) and centres:")
for lo, hi in bands:
    print("   y %d-%d   centre %d" % (lo, hi, (lo + hi) // 2))

# printed horizontal row rules inside the RELATION column
rel = grey[1840:2110, 900:1140]
rule_rows = [1840 + i for i, v in enumerate((rel < 128).sum(axis=1)) if v > 60]
merged = []
for y in rule_rows:
    if merged and y - merged[-1][-1] <= 2:
        merged[-1].append(y)
    else:
        merged.append([y])
rules = [sum(g) // len(g) for g in merged]
print("\nrow rules in the relation column:", rules)

print("\ncells between consecutive rules, with the numeral whose centre falls inside:")
for lo, hi in zip(rules, rules[1:]):
    inside = [(a + b) // 2 for a, b in bands if lo < (a + b) // 2 < hi]
    print("   cell y %d-%d   numeral centre(s) %s" % (lo + 2, hi - 2, inside))
