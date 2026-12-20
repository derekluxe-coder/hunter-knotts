import re, io, sys

path = sys.argv[1] if len(sys.argv) > 1 else "record/hunter-knotts.ged"
lines = io.open(path, encoding="utf-8").read().split("\n")

# GEDCOM 5.5.1 DATE_VALUE grammar, built from the spec productions.
DIG = r"\d"
NUM = r"\d+"
YEAR = r"(?:%s(?:/%s%s)?)" % (NUM, DIG, DIG)          # YEAR_GREG
MON = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)"
ESC = r"(?:@#D[A-Z ]+@ )?"                             # DATE_CALENDAR_ESCAPE
DGREG = r"(?:%s|%s %s|%s %s %s)" % (YEAR, MON, YEAR, NUM, MON, YEAR)
DATE = ESC + DGREG
APPROX = r"(?:ABT|CAL|EST) %s" % DATE
RANGE = r"(?:BEF %s|AFT %s|BET %s AND %s)" % (DATE, DATE, DATE, DATE)
PERIOD = r"(?:FROM %s(?: TO %s)?|TO %s)" % (DATE, DATE, DATE)
PHRASE = r"\(.*\)"
INTD = r"INT %s \(.*\)" % DATE
VAL = re.compile(r"^(?:%s|%s|%s|%s|%s|%s)$" % (DATE, PERIOD, RANGE, APPROX, INTD, PHRASE))

tot = 0
bad = []
for i, l in enumerate(lines, 1):
    m = re.match(r"^(\d) DATE (.*)$", l)
    if not m:
        continue
    tot += 1
    if not VAL.match(m.group(2)):
        bad.append((i, l))

print("file: %s" % path)
print("total DATE lines: %d" % tot)
print("DATE_VALUE grammar failures: %d" % len(bad))
for i, l in bad:
    print("  line %d: %r" % (i, l))
