import json, re, collections
M = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
ev = json.load(open('record/events.json', encoding='utf-8'))
print("=== all date_precision values in events.json ===")
print(collections.Counter(e.get('date_precision') for e in ev))
p = json.load(open('record/persons_joined.json', encoding='utf-8'))
print("=== precisions on person facts in persons_joined ===")
print(collections.Counter(f['precision'] for x in p for k in ('birth', 'death', 'burial')
                          for f in [x.get(k)] if f))
p0 = json.load(open('record/persons.json', encoding='utf-8'))
print("=== raw persons.json fact precisions ===")
print(collections.Counter(f.get('precision') for x in p0 for k in ('birth', 'death', 'burial')
                          for f in [x.get(k)] if f))

print("=== structural traps in record dates ===")
for x in p:
    for k in ('birth', 'death', 'burial'):
        f = x.get(k)
        if not f:
            continue
        d, pr = f['date'], f['precision']
        parts = d.split('-')
        if pr == 'day' and len(parts) != 3:
            print("  day-prec but not 3 parts:", x['id'], k, repr(d))
        if pr == 'month' and len(parts) < 2:
            print("  month-prec but <2 parts:", x['id'], k, repr(d))
        if pr in ('day', 'month'):
            mi = int(parts[1])
            if not 1 <= mi <= 12:
                print("  BAD MONTH INDEX:", x['id'], k, repr(d), mi)
        if pr == 'day' and not 1 <= int(parts[2]) <= 31:
            print("  BAD DAY:", x['id'], k, repr(d))
        y = d.split('/')[0] if pr == 'range' else parts[0]
        if pr != 'before' and not re.fullmatch(r'\d{4}', y):
            print("  NON-4-DIGIT YEAR:", x['id'], k, repr(d), pr)
        if pr == 'range':
            a, b = d.split('/')
            if not (re.fullmatch(r'\d{4}', a) and re.fullmatch(r'\d{4}', b)):
                print("  RANGE PART NOT 4-DIGIT:", x['id'], k, repr(d))
            elif int(a) >= int(b):
                print("  RANGE NOT ASCENDING:", x['id'], k, repr(d))
        if d.count('/') > 1:
            print("  MULTI-SLASH:", x['id'], k, repr(d))
        if '/' in d and pr != 'range' and pr != 'before':
            print("  SLASH OUTSIDE RANGE:", x['id'], k, repr(d), pr)

print("=== .ged DATE legality against 5.5.1 DATE_VALUE ===")
g = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
YR = r'\d{1,4}(?:/\d{2})?'
MON = "|".join(M)
D = '(?:(?:\\d{1,2} )?(?:' + MON + ') )?' + YR
MOD = ['', 'ABT ', 'EST ', 'CAL ', 'BEF ', 'AFT ', 'FROM ', 'TO ']
alts = [m + D for m in MOD] + ['BET ' + D + ' AND ' + D,
                               'FROM ' + D + ' TO ' + D,
                               'INT ' + D + r' \(.*\)', r'\(.*\)']
full = re.compile('^(?:' + '|'.join(alts) + ')$')
bad = []
for i, l in enumerate(g, 1):
    m = re.match(r'^[12] DATE (.*)$', l)
    if m and not full.match(m.group(1)):
        bad.append((i, l))
print("ILLEGAL DATE lines:", len(bad))
for i, l in bad:
    print("   line", i, ":", repr(l))

print("=== HEAD DATE ===")
for i, l in enumerate(g[:15], 1):
    if 'DATE' in l:
        print("   line", i, ":", repr(l))

print("=== events with a date, by type (what the emitter can/cannot carry) ===")
byt = collections.Counter(e['type'] for e in ev if e.get('date'))
print("  ", dict(byt))
print("   total dated events:", sum(byt.values()))
