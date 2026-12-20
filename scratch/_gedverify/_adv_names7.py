import re, json, sys, io
path = sys.argv[1] if len(sys.argv) > 1 else 'record/hunter-knotts.ged'
g = open(path, encoding='utf-8').read()
print("=== FILE:", path, "lines:", len(g.splitlines()))
for m in re.finditer(r'^1 NAME .*/[^/]*[\[\]()?][^/]*/$', g, re.M):
    ln = g[:m.start()].count('\n') + 1
    print("  L%-5d %s" % (ln, repr(m.group(0))))
print('NOTE tags in file:', len(re.findall(r'^\d NOTE\b', g, re.M)))
print('any NOTE substring at all:', len(re.findall(r'NOTE', g)))
ps = json.load(open('record/persons.json', encoding='utf-8'))
withns = [x for x in ps if x.get('name_status')]
print('persons.json count:', len(ps), '| persons with name_status:', len(withns))
for p in withns:
    print('  name_status on', repr(p['name']), 'id', p.get('id'), 'len', len(p['name_status']))
    print('    first40 in .ged:', p['name_status'][:40] in g)
