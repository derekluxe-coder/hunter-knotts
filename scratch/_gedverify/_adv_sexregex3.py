import json, re
events = json.load(open('record/events.json', encoding='utf-8'))
METACHARS = set('[](){}.*+?^$|' + chr(92))

print("=== E. the finding's proposed trigger: rename to 'Josephine (Walker) Waits' ===")
for nm in ['Josephine Waits (nee Walker)'.replace('nee', 'née'),
           'Josephine (Walker) Waits']:
    g = nm.split(",")[0].split()[-1]
    nee = ("née" in nm or "nee " in nm)
    has = any(c in METACHARS for c in g)
    print("  name=%r" % nm)
    print("     _given=%r   has metacharacters? %s   caught by nee-tier? %s" % (g, has, nee))
    try:
        for e in events:
            q = e.get('quote') or ''
            if g and g not in q:
                continue
            re.search(g + r"in\b", q)
        print("     guarded tier-4 run: NO EXCEPTION")
    except Exception as ex:
        print("     guarded tier-4 run: %s: %s" % (type(ex).__name__, ex))

print("\n=== F. what a crash would ACTUALLY require: token must ALSO appear literally in a quote ===")
g = 'Walker)'
fake = [{'id': 'FAKE', 'quote': '... m. Sarah (Walker) in 1831 ...'}]
print("  synthetic quote containing literal %r: %r" % (g, fake[0]['quote']))
try:
    for e in fake:
        q = e['quote']
        if g and g not in q:
            continue
        re.search(g + r"in\b", q)
    print("     -> no exception")
except Exception as ex:
    print("     -> %s: %s" % (type(ex).__name__, ex))
    print("     -> requires BOTH a reworded name AND an event quote containing the literal token")

print("\n=== G. live bytes: SEX actually emitted for the 7 ===")
ged = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
for pid in ['P0175', 'P0176', 'P0044', 'P0045', 'P0193', 'P0196', 'P0010']:
    try:
        i = ged.index("0 @%s@ INDI" % pid)
    except ValueError:
        print("  %s: no INDI record (suppressed/absent)" % pid)
        continue
    blk = []
    for l in ged[i + 1:]:
        if l.startswith('0 '):
            break
        blk.append(l)
    sex = next((l for l in blk if l.startswith('1 SEX')), '(none)')
    nm = next((l for l in blk if l.startswith('1 NAME')), '(none)')
    print("  line %-5d %s  %-46s %s" % (i + 1, pid, nm, sex))
