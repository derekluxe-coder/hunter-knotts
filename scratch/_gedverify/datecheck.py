import re, collections
L = open('record/hunter-knotts.ged', encoding='utf-8').read().splitlines()
dates = [(i + 1, l.split(' ', 2)[2]) for i, l in enumerate(L) if re.match(r'^\d DATE ', l)]
print("total DATE lines:", len(dates))
M = "JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC"
YEAR = r"\d{1,4}(?:/\d{2})?"          # 5.5.1 YEAR_GREG := <NUMBER> | <NUMBER>/<DIGIT><DIGIT>
D = rf"(?:(?:\d{{1,2}} )?(?:(?:{M}) )?{YEAR})"
DV = re.compile(
    rf"^(?:{D}|(?:ABT|CAL|EST) {D}|BEF {D}|AFT {D}|BET {D} AND {D}"
    rf"|FROM {D}(?: TO {D})?|TO {D}|INT {D} \(.*\)|\(.*\))$")
bad = [(n, v) for n, v in dates if not DV.match(v)]
print("DATE values failing a 5.5.1 DATE_VALUE grammar:", len(bad))
for n, v in bad:
    print("   line", n, "->", repr(v))
print("shapes:", collections.Counter(re.sub(r'\d+', 'N', v) for n, v in dates).most_common(10))
