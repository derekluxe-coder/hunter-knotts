import re
txt = open('scratch/_s22/_adv_verify/my_djvu.txt', encoding='utf-8', errors='replace').read()
lines = txt.split('\n')

print('=== every line containing Felinda / Belinda / Melinda (any surname) ===')
for i, l in enumerate(lines):
    if re.search(r'(?i)[FBM]elinda', l):
        print(i + 1, '|', l.strip())

print()
print('=== every line mentioning 1888 with Steph/Stev ===')
for i, l in enumerate(lines):
    if '1888' in l and re.search(r'(?i)ste[pv]', l):
        print(i + 1, '|', l.strip())

print()
print('=== count of lines containing CH-15 and 90 as a page ===')
n = 0
for i, l in enumerate(lines):
    if re.search(r'CH[-\s]?15\s+90\b', l):
        n += 1
        print(i + 1, '|', l.strip())
print('total CH-15 p90 rows found:', n)
