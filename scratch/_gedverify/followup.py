import re

spec = open(r"C:\users\derek\hunter-knotts\scratch\_gedverify\ged551_text.txt", encoding="utf-8").read()
i = spec.find("NAME_TEXT:=")
print("--- VERBATIM SPEC, NAME_TEXT primitive ---")
print(spec[i:i+130])
j = spec.find("NAME_PERSONAL:=")
print("\n--- VERBATIM SPEC, NAME_PERSONAL primitive ---")
print(spec[j:j+260])
k = spec.find("NAME_PIECE_SUFFIX:=")
print("\n--- VERBATIM SPEC, NAME_PIECE_SUFFIX example (spec's own name string with periods) ---")
print(spec[k:k+300])
# spec's own sample NAME lines in the example transmission
print("\n--- spec's own '1 NAME'/'n NAME' sample lines ---")
for m in re.finditer(r'^[0-9n]\s+NAME\s+\S.*$', spec, re.M):
    print(repr(m.group(0)))

print("\n\n=== FILE SIDE ===")
p = r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
lines = open(p, encoding='utf-8').read().split('\n')
names = [(i, l[7:]) for i, l in enumerate(lines, 1) if l.startswith('1 NAME ')]
print("max chars:", max(len(v) for _, v in names), " max utf8 bytes:", max(len(v.encode('utf-8')) for _, v in names))
print("over 120 chars:", [(i, v) for i, v in names if len(v) > 120])
print("\nNAME values with curly quotes / em dash / apostrophe / period (all 'special characters not considered diacritics' under the same clause, NOT counted in the finding's 28):")
extra = [(i, v) for i, v in names if re.search(r'[\u201c\u201d\u2014.\u2019\']', v) and not re.search(r'[,()\[\]0-9]', v)]
for i, v in extra:
    print(" ", i, repr(v))
print("count of such additional lines:", len(extra))
