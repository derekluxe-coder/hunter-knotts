#!/usr/bin/env python3
"""Deck-level cross-check of claim c1, independent of build_deck.py.

For every card in the deck and every (run_id, slot) read it cites:
  1. re-cut the card's region from the card's source at that RUN's recorded
     scale and compare bytes to scratch/vision_test/engine/<run>/<slot>.jpg;
  2. confirm the key.json entry for that slot carries the card's expect;
  3. confirm the slot the card cites is exactly the INSERTION-ORDER positional
     partner of the spec whose region equals the card's region (and report what
     the sorted-slot-name join would have said instead).
"""
import io, json, os, sys, collections
from PIL import Image

WS = r"C:\users\derek\hunter-knotts"
ENG = os.path.join(WS, "scratch", "vision_test", "engine")
DECK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WS, "scratch", "flashcards", "_deck_run1.json")


def cut_bytes(src, region, scale):
    im = Image.open(src)
    if region:
        x, y, w, h = region
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), im.width - x), min(int(h), im.height - y)
        im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=95)
    return b.getvalue()


runs = {r["run_id"]: r for r in json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))}
deck = json.load(open(DECK, encoding="utf-8"))
st = collections.Counter()
bad = []
name_join_would_differ = 0

for card in deck["cards"]:
    src = card["source"]["absolute_path"]
    region = card["region_native"]
    expect = card["expect"]
    for reader, lst in card["reads"].items():
        for rd in lst:
            st["reads_checked"] += 1
            rid, slot = rd["run_id"], rd["slot"]
            r = runs.get(rid)
            if not r:
                bad.append((card["card_id"], rid, slot, "run_id not in runs.json")); continue
            specs = r.get("control_specs") or []
            key = json.load(open(os.path.join(ENG, rid + "_key.json"), encoding="utf-8"))
            ctrls = [(f, e) for f, e in key["entries"].items() if e.get("role") == "control"]
            ins = [f for f, _ in ctrls]
            srt = sorted(ins)
            # which spec index has this card's region?
            idxs = [i for i, s in enumerate(specs) if list(s.get("region") or []) == list(region)]
            if len(idxs) != 1:
                bad.append((card["card_id"], rid, slot, f"region matches {len(idxs)} specs")); continue
            i = idxs[0]
            if ins[i] != slot:
                bad.append((card["card_id"], rid, slot, f"positional partner is {ins[i]}")); continue
            st["slot_is_positional_partner"] += 1
            if srt[i] != slot:
                name_join_would_differ += 1
                st["name_join_expect_" + str(key["entries"][srt[i]]["expect"] == expect)] += 1
            if key["entries"][slot]["expect"] != expect:
                bad.append((card["card_id"], rid, slot, "key expect != card expect")); continue
            st["key_expect_matches_card"] += 1
            # byte reproduction against the archived slot the reader saw
            p = os.path.join(ENG, rid, slot + ".jpg")
            if not os.path.exists(p):
                st["archived_slot_missing"] += 1; continue
            got = cut_bytes(src, specs[i].get("region"), specs[i].get("scale", 1))
            if got == open(p, "rb").read():
                st["byte_identical"] += 1
            else:
                st["byte_MISMATCH"] += 1
                bad.append((card["card_id"], rid, slot, "bytes differ"))

print("deck file:", DECK, "| cards:", len(deck["cards"]))
print(json.dumps(dict(st), indent=1))
print("reads where the sorted-slot-name join would have picked a DIFFERENT slot:", name_join_would_differ)
print("failures:", len(bad))
for b in bad[:15]:
    print("   ", b)
# deck-level totals it publishes
print("deck counts block:", json.dumps(deck.get("counts"), indent=1)[:600])
