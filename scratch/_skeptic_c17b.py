import json, os, glob, collections

os.chdir(r"C:\users\derek\hunter-knotts")
ENG = 'scratch/vision_test/engine'

print("=== 1. the two de1777 pending.json, read directly ===")
for p in ["scratch/vision_test/engine/de1777-baptism-parents__cowork-fable__20260912_015441/pending.json",
          "scratch/vision_test/engine/de1777-baptism-parents__cowork-opus__20260912_015441/pending.json"]:
    print("---", p, "exists:", os.path.exists(p))
    d = json.load(open(p, encoding='utf-8'))
    print("    top keys:", list(d.keys()))
    print("    run_id:", d.get('run_id'), "| reader:", d.get('reader'), "| status:", d.get('status'))
    print("    image (main):", d.get('image'))
    specs = d.get('control_specs') or []
    print("    len(control_specs) =", len(specs))
    for i, s in enumerate(specs):
        print("      [%d] image=%s region=%s scale=%s" % (i, s.get('image'), s.get('region'), s.get('scale')))

print()
print("=== 2. are those run_ids in runs.json (the deck's denominator)? ===")
runs = json.load(open(os.path.join(ENG, 'runs.json'), encoding='utf-8'))
ids = {r.get('run_id') for r in runs}
for rid in ["de1777-baptism-parents__cowork-fable__20260912_015441",
            "de1777-baptism-parents__cowork-opus__20260912_015441"]:
    print("  in runs.json:", rid in ids, "|", rid)
print("  any run_id containing 'de1777':", [i for i in ids if 'de1777' in i])
print("  any run_id containing '20260912_0154':", [i for i in ids if '20260912_0154' in i])

print()
print("=== 3. exact count of matricula in control_specs across REAL distinct pending files ===")
seen = {}
for p in glob.glob('**/pending.json', recursive=True):
    rp = os.path.realpath(p)
    if rp in seen:
        continue
    seen[rp] = p
print("distinct pending.json on disk:", len(seen))
mat = collections.Counter()
for rp, p in seen.items():
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    for s in (d.get('control_specs') or []):
        img = (s.get('image') or '').replace('\\', '/')
        if 'matricula' in img.lower():
            mat[(p, img)] += 1
print("TOTAL matricula entries in control_specs across distinct pending.json:", sum(mat.values()))
for (p, img), v in sorted(mat.items()):
    print("   %d x %s   in %s" % (v, img, p))

print()
print("=== 4. does the referenced matricula frame exist on disk? ===")
f = 'scratch/matricula/216_folio97_1777.jpg'
print("  ", f, "exists:", os.path.exists(f), os.path.getsize(f) if os.path.exists(f) else '')

print()
print("=== 5. mcp_crops files named in pending control_specs but NOT in deck's 22 ===")
deck = json.load(open('scratch/flashcards/deck.json', encoding='utf-8'))
deck_excl = set(deck['sources']['excluded_german_latin'])
pend_mcp = collections.Counter()
for rp, p in seen.items():
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    for s in (d.get('control_specs') or []):
        img = (s.get('image') or '').replace('\\', '/')
        if '/mcp_crops/' in img.lower():
            pend_mcp[img] += 1
for k, v in sorted(pend_mcp.items()):
    print("   %2d  %s   in_deck_22=%s" % (v, k, k in deck_excl))

print()
print("=== 6. what the DECK_17SEP.md prose says about matricula ===")
txt = open('scratch/flashcards/DECK_17SEP.md', encoding='utf-8').read()
for i, line in enumerate(txt.splitlines(), 1):
    if 'matricula' in line.lower() or 'german' in line.lower() or 'Latin' in line:
        print("   L%d: %s" % (i, line.strip()))
