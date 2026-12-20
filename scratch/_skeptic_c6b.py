import json, os, filecmp

os.chdir("C:/users/derek/hunter-knotts")
d = json.load(open("scratch/flashcards/deck.json", encoding="utf-8"))
cs = d["cards"]

pairs = sorted({(c["source"]["recorded_path"], c["source"]["byte_identical_copies"][0])
                for c in cs})
print("distinct (scratch source -> deploy twin) pairs:", len(pairs))
bad = 0
for src, twin in pairs:
    same = filecmp.cmp(src, twin, shallow=False)
    a, b = os.path.getsize(src), os.path.getsize(twin)
    if not same or a != b:
        bad += 1
        print("  NOT IDENTICAL", src, twin, a, b)
print("literal byte-for-byte identical (filecmp shallow=False):", len(pairs) - bad,
      "of", len(pairs), "distinct sources")

cards_per_src = {}
for c in cs:
    cards_per_src.setdefault(c["source"]["recorded_path"], 0)
    cards_per_src[c["source"]["recorded_path"]] += 1
print("cards covered by those sources:", sum(cards_per_src.values()))
for src, twin in pairs:
    print("  %2d cards  %s  ->  %s" % (cards_per_src[src], src, twin))
