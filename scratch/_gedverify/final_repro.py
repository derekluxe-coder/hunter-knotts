"""One runnable reproduction of every DATE-dimension claim. Read-only."""
import json, re, collections

M = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def g_date(d, prec):                       # verbatim copy of build.py:250-258
    if not d:
        return None
    if prec == "range" and "/" in d:
        a, b = d.split("/")
        return "BET %s AND %s" % (a, b)
    parts = d.split("-")
    if prec == "day" and len(parts) == 3:
        return "%d %s %s" % (int(parts[2]), M[int(parts[1]) - 1], parts[0])
    if prec == "month" and len(parts) >= 2:
        return "%s %s" % (M[int(parts[1]) - 1], parts[0])
    return "ABT %s" % parts[0] if prec == "year" else parts[0]


G = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
P = json.load(open('record/persons_joined.json', encoding='utf-8'))
EV = json.load(open('record/events.json', encoding='utf-8'))

# ---- 1. every DATE line in the file, by level -------------------------------
lv = collections.Counter(l.split(' ')[0] for l in G if re.match(r'^\d+ DATE ', l))
print("1. DATE lines by level:", dict(lv), " total", sum(lv.values()))

# ---- 2. .ged vs persons_joined, fact by fact --------------------------------
cur = tag = None
got = {}
for i, l in enumerate(G, 1):
    m = re.match(r'^0 @(P\d+)@ INDI$', l)
    if m:
        cur, tag = m.group(1), None
        continue
    if l.startswith('0 '):
        cur = tag = None
        continue
    m = re.match(r'^1 (BIRT|DEAT|BURI)$', l)
    if m and cur:
        tag = m.group(1)
        continue
    if l.startswith('1 '):
        tag = None
        continue
    m = re.match(r'^2 DATE (.*)$', l)
    if m:
        got[(cur, tag)] = (m.group(1), i)
exp = {}
for p in P:
    for t, k in (("BIRT", "birth"), ("DEAT", "death"), ("BURI", "burial")):
        f = p.get(k)
        if f and g_date(f['date'], f['precision']):
            exp[(p['id'], t)] = (g_date(f['date'], f['precision']), f['date'], f['precision'])
print("2. expected %d / emitted %d / mismatches %d / dropped (g_date None) %d"
      % (len(exp), len(got),
         sum(1 for k in set(exp) | set(got)
             if k not in exp or k not in got or exp[k][0] != got[k][0]),
         sum(1 for p in P for k in ('birth', 'death', 'burial')
             if p.get(k) and not g_date(p[k]['date'], p[k]['precision']))))

# ---- 3. 5.5.1 DATE_VALUE legality ------------------------------------------
YR = r'\d{1,4}(?:/\d{2})?'
D = '(?:(?:\\d{1,2} )?(?:' + "|".join(M) + ') )?' + YR
alts = [m + D for m in ('', 'ABT ', 'EST ', 'CAL ', 'BEF ', 'AFT ', 'FROM ', 'TO ')] + \
       ['BET ' + D + ' AND ' + D, 'FROM ' + D + ' TO ' + D, 'INT ' + D + r' \(.*\)', r'\(.*\)']
ok = re.compile('^(?:' + '|'.join(alts) + ')$')
bad = [(i, l) for i, l in enumerate(G, 1)
       if re.match(r'^\d+ DATE ', l) and not ok.match(l.split(' DATE ', 1)[1])]
print("3. ILLEGAL DATE_VALUE lines:", len(bad))
for i, l in bad:
    print("     line %d: %r   <- record says %r" % (i, l, 'before 1776'))

# ---- 4. ABT emitted for precision 'year' -----------------------------------
evx = {e['event_id']: e for e in EV}
print("4. ABT lines and whether the record claims approximation:")
for p in P:
    for t, k in (("BIRT", "birth"), ("DEAT", "death"), ("BURI", "burial")):
        f = p.get(k)
        if f and f['precision'] == 'year':
            e = evx.get(f.get('event_id'), {})
            print("     %s %-30s ged=%-9r conf=%-9s life=%r" %
                  (p['id'], p['name'][:30], got[(p['id'], t)][0], f.get('confidence'),
                   p.get('life_string')))
            print("        quote: %r" % ((e.get('quote') or '')[:110],))

# ---- 5. slashes: range vs dual-date ----------------------------------------
print("5. record dates containing '/':")
for p in P:
    for k in ('birth', 'death', 'burial'):
        f = p.get(k)
        if f and '/' in f['date']:
            print("     %s %-8s %-11r prec=%-8r -> ged %r" %
                  (p['id'], k, f['date'], f['precision'],
                   got[(p['id'], {'birth': 'BIRT', 'death': 'DEAT', 'burial': 'BURI'}[k])][0]))

# ---- 6. dated facts the emitter has no tag for -----------------------------
mar = [(p['id'], p['marriage']['date'], p['marriage']['precision'])
       for p in P if p.get('marriage')]
print("6. person marriage facts with a date: %d (distinct date/prec %d); "
      "structural MARR lines in .ged: %d"
      % (len(mar), len(set((d, q) for _, d, q in mar)),
         sum(1 for l in G if l.split(' ')[1:2] == ['MARR'])))
print("   dated marriage events in events.json:",
      sum(1 for e in EV if e['type'] == 'marriage' and e.get('date')))
