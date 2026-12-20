import json, collections, re, os

D = r"C:\users\derek\hunter-knotts\scratch\flashcards"
d = json.load(open(os.path.join(D, "deck.json"), encoding="utf-8"))
cards = d["cards"]

dates = collections.Counter()
per_card = {}
for c in cards:
    newest = None
    for fam, rs in c["reads"].items():
        for r in rs:
            m = re.search(r"(\d{8})_(\d{6})$", r["run_id"])
            if m:
                ts = m.group(1) + m.group(2)
                dates[m.group(1)] += 1
                if newest is None or ts > newest:
                    newest = ts
    per_card[c["card_id"]] = newest

print("READ-RUN DATES (yyyymmdd -> n reads):")
for k in sorted(dates):
    print("   ", k, dates[k])

h = collections.Counter((v[:8] if v else "NONE") for v in per_card.values())
print("\nnewest read-run per card, by date:")
for k in sorted(h):
    print("   ", k, h[k])

post = [cid for cid, v in per_card.items() if v and v >= "20260917"]
print("\ncards with a read run ON 17 Sep 2026:", len(post), post[:10])

print("\ncard_jpeg.recut_fresh:", dict(collections.Counter(c["card_jpeg"].get("recut_fresh") for c in cards)))
print("card_jpeg.reused_old_crop:", dict(collections.Counter(c["card_jpeg"].get("reused_old_crop") for c in cards)))

print("\ndeck built:", d["built"])
print("deck counts:", json.dumps(d["counts"], indent=2))
