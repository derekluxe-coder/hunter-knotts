import json, re, sys
v = json.load(open(r'C:\Users\derek\hunter-knotts\scratch\_s0930c\preview_entries_v2.json', encoding='utf-8'))

def walk(o, path):
    if isinstance(o, dict):
        for k, x in o.items():
            yield from walk(x, path + '/' + k)
    elif isinstance(o, list):
        for i, x in enumerate(o):
            p = path + f'[{i}]'
            if isinstance(x, dict) and 'reading_id' in x:
                p = path + '/' + x['reading_id']
            yield from walk(x, p)
    elif isinstance(o, str):
        yield path, o

pats = {
    'ascii ...': r'\.\.\.',
    'unicode ellipsis': '\u2026',
    'eight months': r'eight months',
    'entry 8': r'(?i)\bentry 8\b',
    'PENDING': r'REVIEW SENTENCE PENDING',
    'this couple': r'this couple',
    'names her': r'names her\b',
    'same scribe': r'same scribe',
    'Dec word': r'\bDec\b',
    'r0662-r0663': r'r0662-r0663',
    'Humprechtshausen bride': r'Humprechtshausen bride',
    'assisting priest': r'assisting priest',
    'not the shape': r'not the shape',
    '24 May': r'24 May',
    'p:m:': r'p:m:',
    '1822': r'1822',
}
for name, p in pats.items():
    print('=====', name)
    for path, s in walk(v, ''):
        for m in re.finditer(p, s):
            a = max(0, m.start() - 100); b = min(len(s), m.end() + 100)
            print(f'  {path}: ...{s[a:b]}...'.replace('\n', ' '))
