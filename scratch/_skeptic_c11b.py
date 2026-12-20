import json, collections, os

D = r"C:\users\derek\hunter-knotts\scratch\flashcards"
d = json.load(open(os.path.join(D, "deck.json"), encoding="utf-8"))
cards = d["cards"]

print("deck_scale (shipped):", collections.Counter(c["deck_scale"] for c in cards))
print("recorded_scales_across_runs (what readers saw):",
      collections.Counter(tuple(c["recorded_scales_across_runs"]) for c in cards))

same = 0
diff = 0
for c in cards:
    if c["deck_scale"] in c["recorded_scales_across_runs"]:
        same += 1
    else:
        diff += 1
print("\nshipped card cut at a scale SOME reader actually saw:", same)
print("shipped card cut at a scale NO reader ever saw      :", diff)

print("\nprovenance_check.archived_crops_checked (per card):",
      collections.Counter(c["provenance_check"]["archived_crops_checked"] for c in cards))

# any numeric field that could be a stroke count?
print("\nall scalar-ish field names on cards:")
names = set()
for c in cards:
    names.update(c.keys())
print(sorted(names))

# does the deck anywhere carry a per-card count of minims/ascenders/bowls?
import re
blob = json.dumps(cards, ensure_ascii=False)
for w in ["minim", "ascender", "bowl", "closed letter", "stroke"]:
    hits = re.findall(r".{70}" + re.escape(w) + r".{70}", blob, re.I)
    uniq = sorted(set(h.replace("\\n", " ") for h in hits))
    print(f"\n--- contexts for '{w}' ({len(hits)} hits, {len(uniq)} distinct) ---")
    for u in uniq[:4]:
        print("   ...", u, "...")
