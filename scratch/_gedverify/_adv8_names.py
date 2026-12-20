import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for path in ['scratch/_gedverify/_audited_59bd9eb.ged','record/hunter-knotts.ged']:
    g = open(path, encoding='utf-8').read()
    print('==== ', path, ' ====')
    lines = g.split('\n')
    hits = 0
    for i, ln in enumerate(lines, 1):
        m = re.match(r'^1 NAME (.*?) /([^/]*)/\s*$', ln)
        if not m: continue
        given = m.group(1).strip()
        if re.search(r'["“”‘’()]', given):
            hits += 1
            print(f'  L{i}  given={given!r}  surn={m.group(2)!r}')
    print('  total NAME lines:', sum(1 for l in lines if l.startswith('1 NAME ')))
    print('  punctuated-given hits:', hits)
    print('  NICK:', len(re.findall(r'^\d NICK\b', g, re.M)), ' SURN:', len(re.findall(r'^\d SURN\b', g, re.M)),
          ' GIVN:', len(re.findall(r'^\d GIVN\b', g, re.M)), ' NAME(any lvl):', len(re.findall(r'^\d NAME\b', g, re.M)))
