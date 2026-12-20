import re
# GEDCOM 5.5.1 DATE_VALUE, built from ged551.txt productions (lines 2153-2214, 3087-3089)
M = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)"
YG = r"(?:\d{3,4}(?:/\d\d)?)"                      # YEAR_GREG
D  = r"(?:\d{1,2})"
DATE = rf"(?:(?:{YG}(?:\s*B\.C\.)?)|(?:{M}\s+{YG})|(?:{D}\s+{M}\s+{YG}))"
DATE_APPROX = rf"(?:(?:ABT|CAL|EST)\s+{DATE})"
DATE_RANGE  = rf"(?:BEF\s+{DATE}|AFT\s+{DATE}|BET\s+{DATE}\s+AND\s+{DATE})"
DATE_PERIOD = rf"(?:FROM\s+{DATE}(?:\s+TO\s+{DATE})?|TO\s+{DATE})"
PHRASE      = r"(?:\(.*\))"
INT         = rf"(?:INT\s+{DATE}\s+{PHRASE})"
DATE_VALUE  = re.compile(rf"^(?:{DATE}|{DATE_PERIOD}|{DATE_RANGE}|{DATE_APPROX}|{INT}|{PHRASE})$")
bad = []; n = 0
for i, line in enumerate(open(r"record/hunter-knotts.ged", encoding="utf-8"), 1):
    line = line.rstrip("\n")
    m = re.match(r"^(\d+) DATE (.*)$", line)
    if m:
        n += 1
        if not DATE_VALUE.match(m.group(2)):
            bad.append((i, m.group(1), m.group(2)))
print(f"DATE lines checked: {n}")
print(f"ungrammatical: {len(bad)}")
for b in bad: print("  line", b[0], "level", b[1], "value", repr(b[2]))
