import json, os, glob, collections, sys

WS = r"C:\users\derek\hunter-knotts"
os.chdir(WS)

def norm(p):
    return (p or "").replace("\\", "/")

print("=== A. pending.json carriers of control_specs ===")
pend = glob.glob('scratch/vision_test/engine/**/pending.json', recursive=True) + \
       glob.glob('out/**/pending.json', recursive=True) + \
       glob.glob('scratch/**/pending.json', recursive=True)
pend = sorted(set(pend))
print("pending.json files found:", len(pend))
mat = collections.Counter(); other = collections.Counter(); withspec = 0
for p in pend:
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        print("ERR", p, e); continue
    specs = d.get('control_specs') or []
    if specs: withspec += 1
    for s in specs:
        img = norm(s.get('image'))
        if 'matricula' in img.lower():
            mat[(p, img)] += 1
        else:
            other[img] += 1
print("pending files WITH control_specs:", withspec)
print("MATRICULA hits in pending control_specs:", sum(mat.values()))
for (p, img), v in sorted(mat.items()):
    print("  %dx  %s\n        -> %s" % (v, p, img))
print("non-matricula images in pending control_specs:")
for k, v in sorted(other.items()):
    print("   %4d  %s" % (v, k))

print()
print("=== B. brute grep: ANY json/jsonl in repo with both control_specs and matricula ===")
hits = []
for root, dirs, files in os.walk('.'):
    if '.git' in root.split(os.sep):
        continue
    for f in files:
        if not f.lower().endswith(('.json', '.jsonl')):
            continue
        fp = os.path.join(root, f)
        try:
            if os.path.getsize(fp) > 80_000_000:
                continue
            txt = open(fp, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if 'control_specs' in txt and 'matricula' in txt.lower():
            hits.append(fp)
print("files containing BOTH tokens:", len(hits))
for h in hits:
    print("  ", h)

print()
print("=== C. runs.json: every run, raw, with skip-reason accounting ===")
ENG = 'scratch/vision_test/engine'
runs = json.load(open(os.path.join(ENG, 'runs.json'), encoding='utf-8'))
EXCL = ("/matricula/", "/mcp_crops/")
tot = 0
raw_by_tree = collections.Counter()
skipped_specs = collections.Counter()   # specs in runs the miner dropped BEFORE classifying
classified_excl = collections.Counter()
for r in runs:
    specs = r.get('control_specs') or []
    if not specs:
        continue
    kp = os.path.join(ENG, r['run_id'] + '_key.json')
    key_ok = os.path.exists(kp)
    n_ctrl = None
    if key_ok:
        try:
            key = json.load(open(kp, encoding='utf-8'))
            n_ctrl = sum(1 for f, e in key.get('entries', {}).items() if e.get('role') == 'control')
        except Exception:
            key_ok = False
    reached = key_ok and (n_ctrl == len(specs))
    for s in specs:
        tot += 1
        img = norm(s.get('image'))
        low = '/' + img.lower().lstrip('/')
        tree = 'matricula' if '/matricula/' in low else ('mcp_crops' if '/mcp_crops/' in low else 'other')
        raw_by_tree[tree] += 1
        if not reached:
            skipped_specs[(tree, 'missing_key' if not key_ok else 'len_mismatch')] += 1
        elif tree in ('matricula', 'mcp_crops'):
            classified_excl[img] += 1
print("raw control_specs entries in runs.json:", tot)
print("raw by tree:", dict(raw_by_tree))
print("specs in runs the miner ABORTED before classification:", dict(skipped_specs))
print("classified-excluded total:", sum(classified_excl.values()))
for k, v in sorted(classified_excl.items()):
    print("   %3d  %s" % (v, k))

print()
print("=== D. deck.json sources.excluded_german_latin vs my recount ===")
d = json.load(open('scratch/flashcards/deck.json', encoding='utf-8'))
deck_excl = d['sources']['excluded_german_latin']
print("deck says:", json.dumps(deck_excl, indent=1))
print("deck sum:", sum(deck_excl.values()))
print("my recount sum:", sum(classified_excl.values()))
print("dicts identical:", dict(deck_excl) == dict(classified_excl))
print("deck counts.control_crops_excluded_german_latin:",
      d['counts'].get('control_crops_excluded_german_latin'))
print("deck mine_stats-ish keys:", list(d['counts'].keys()))

print()
print("=== E. do the 5 mcp_crops files actually exist on disk? ===")
for k in deck_excl:
    print("   exists=%-5s  %s" % (os.path.exists(k), k))

print()
print("=== F. does any matricula file exist that IS referenced anywhere as a control? ===")
print("scratch/matricula jpg count:", len(glob.glob('scratch/matricula/*.jpg')))
