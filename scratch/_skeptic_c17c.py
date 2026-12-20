import json, os, glob, collections
os.chdir(r"C:\users\derek\hunter-knotts")

print("=== other run ledgers named runs.json* / runs.jsonl ===")
for p in glob.glob('**/runs.json*', recursive=True):
    if '.git' in p.split(os.sep):
        continue
    print("  ", p, os.path.getsize(p))

print()
print("=== runs.json: any run mentioning matricula ANYWHERE in its record ===")
runs = json.load(open('scratch/vision_test/engine/runs.json', encoding='utf-8'))
n = 0
for r in runs:
    s = json.dumps(r)
    if 'matricula' in s.lower():
        n += 1
        print("  run_id=%s target=%s status=%s has_control_specs=%s" %
              (r.get('run_id'), r.get('target_id'), r.get('status'), bool(r.get('control_specs'))))
        cs = r.get('control_specs') or []
        print("     control_spec images:", [c.get('image') for c in cs])
        print("     target_spec image:", (r.get('target_spec') or {}).get('image'))
print("runs mentioning matricula at all:", n)

print()
print("=== any run with target_id like de1777 / baptism ===")
for r in runs:
    t = (r.get('target_id') or '')
    if 'de1777' in t or 'baptism' in t.lower():
        print("  ", r.get('run_id'), t, r.get('status'))

print()
print("=== the de1777 pending runs: do their blind crop folders exist (i.e. were they really cut)? ===")
for rid in ["de1777-baptism-parents__cowork-fable__20260912_015441",
            "de1777-baptism-parents__cowork-opus__20260912_015441"]:
    d = os.path.join('scratch/vision_test/engine', rid)
    print("  ", rid, "dir exists:", os.path.isdir(d),
          "| files:", sorted(os.listdir(d)) if os.path.isdir(d) else None)

print()
print("=== FINAL literal test of the claim, stated two ways ===")
# (a) over runs.json only  (b) over every control_specs[] on disk
def scan(paths, keyfn):
    c = collections.Counter()
    for p in paths:
        try:
            d = json.load(open(p, encoding='utf-8'))
        except Exception:
            continue
        for obj in (d if isinstance(d, list) else [d]):
            for s in (obj.get('control_specs') or []):
                img = (s.get('image') or '').replace('\\', '/').lower()
                c['matricula' if '/matricula/' in img else ('mcp_crops' if '/mcp_crops/' in img else 'other')] += 1
    return c

seen = {}
for p in glob.glob('**/pending.json', recursive=True):
    seen.setdefault(os.path.realpath(p), p)
a = scan(['scratch/vision_test/engine/runs.json'], None)
b = scan(list(seen.values()), None)
print("  (a) runs.json only            :", dict(a))
print("  (b) all pending.json on disk  :", dict(b))
tot = collections.Counter(a); tot.update(b)
print("  (a+b) every control_specs[]   :", dict(tot))
print()
print("  CLAIM 'no matricula in ANY control_specs[] at all' ->",
      "TRUE" if tot['matricula'] == 0 else "FALSE  (matricula appears %d times)" % tot['matricula'])
print("  CLAIM 'the 22 excluded come from mcp_crops' ->",
      "TRUE for runs.json denominator (mcp_crops=%d, matricula=%d)" % (a['mcp_crops'], a['matricula']))
