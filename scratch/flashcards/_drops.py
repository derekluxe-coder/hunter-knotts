import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "deck.json"), encoding="utf-8"))
print("--- dropped: not EXACT on every family read ---")
for x in d["dropped_cards"]:
    if "EXACT" in x["reason"]:
        bad = "; ".join(f"{b['reader']} read {b['read']!r}"
                        + (" [engine _agrees would PASS it]" if b["agrees_under_engine"] else "")
                        for b in x["disagreeing_reads"])
        print(f"  expect {x['expect']!r:14} {x['source']:44} {bad}")
print("--- dropped: not read by both families ---")
for x in d["dropped_cards"]:
    if "both families" in x["reason"]:
        print(f"  expect {x['expect']!r:14} {x['source']:44} readers={x['readers']} n={x['n_reads']}")
szs = [(c["ink"]["card_px"][0] * c["ink"]["card_px"][1], c["ink"]["card_px"], c["card_id"])
       for c in d["cards"]]
szs.sort()
print("smallest card:", szs[0][1], szs[0][2], " largest:", szs[-1][1], szs[-1][2])
