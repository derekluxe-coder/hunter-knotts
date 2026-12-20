import json, re
events = json.load(open('record/events.json', encoding='utf-8'))
people = {p['id']: p for p in json.load(open('record/persons_joined.json', encoding='utf-8'))}
ids = ['P0175','P0176','P0044','P0045','P0193','P0196','P0010']

print("=== A. the 7 names: does the guard at build.py:330 ever let line 336 run? ===")
for i in ids:
    p = people.get(i)
    if not p:
        print(f"  {i}: NOT PRESENT in persons_joined.json"); continue
    g = p["name"].split(",")[0].split()[-1] if p["name"] else ""
    passes = [e.get('id') for e in events if g and g in (e.get('quote') or '')]
    # now run guarded loop exactly as build.py does
    try:
        for _e in events:
            _q = _e.get("quote") or ""
            if g and g not in _q: continue
            re.search(g + r"in\b", _q)
        err = "no exception"
    except Exception as ex:
        err = f"{type(ex).__name__}: {ex}"
    print(f"  {i:6} name={p['name']!r:36} _given={g!r:12} quotes passing guard={len(passes):3}  guarded result: {err}")

print("\n=== B. the finding's method (NO guard) vs build.py's method (WITH guard) ===")
for i in ['P0175','P0193']:
    g = people[i]["name"].split(",")[0].split()[-1]
    try:
        re.compile(g + r"in\b"); c = "compiles"
    except Exception as ex: c = f"{type(ex).__name__}: {ex}"
    unguarded = 0; err = None
    try:
        for e in events:
            if re.search(g + r"in\b", e.get('quote') or ''): unguarded += 1
    except Exception as ex: err = f"{type(ex).__name__}: {ex}"
    guarded = 0
    for e in events:
        q = e.get('quote') or ''
        if g and g not in q: continue
        if re.search(g + r"in\b", q): guarded += 1
    print(f"  {i} _given={g!r}: compile-> {c}")
    print(f"       UNGUARDED (finding's script): {'RAISES '+err if err else str(unguarded)+' quote matches'}")
    print(f"       GUARDED   (build.py:330-336) : {guarded} quote matches, no exception")

print("\n=== C. is the 'Baumlein' quote reachable for _given='[James]'? ===")
for e in events:
    q = e.get('quote') or ''
    if 'Bäumlein' in q and 'pudica' in q:
        print(f"  {e.get('id')}: contains literal '[James]'? {'[James]' in q}  -> guard at :330 {'PASSES' if '[James]' in q else 'SKIPS this event (continue)'}")
        break

print("\n=== D. does the real build even reach tier 4 for these? (tiers 1-3) ===")
for i in ids:
    p = people.get(i)
    if not p: continue
    t = None
    if p.get("ahn") and p["ahn"][0] > 1: t = "1-parity"
    elif p.get("ahn") == [1]: t = "1-self"
    if t is None:
        for _e in events:
            if _e.get("type") != "parentage": continue
            pr = _e.get("parents") or []
            if len(pr) == 2 and p["name"] in pr: t = "2-parentage"; break
    if t is None and ("née" in p["name"] or "nee " in p["name"]): t = "3-nee"
    print(f"  {i:6} ahn={str(p.get('ahn')):8} settled_by={t or 'REACHES TIER 4'}")
