# READ-ONLY: characterise the parentage token match in generate.py tier() lines 110-116.
import json, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
persons = json.load(open("out/persons_joined.json", encoding="utf-8"))
events = json.load(open("record/events.json", encoding="utf-8"))

raw = open("record/events.json", encoding="utf-8").read()
print("events.json NFC-normalised?", raw == unicodedata.normalize("NFC", raw),
      " NFD?", raw == unicodedata.normalize("NFD", raw))
rawp = open("out/persons_joined.json", encoding="utf-8").read()
print("persons_joined NFC?", rawp == unicodedata.normalize("NFC", rawp))

pe = [e for e in events if e.get("type") == "parentage"]
print("\nparent-name -> toks[:2] -> which charted persons it matches")
multi = 0
nomatch = 0
for e in pe:
    for nm in (e.get("parents") or []):
        toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]
        if not toks:
            print(f"  {nm!r:62} toks=[] -> NO TOKENS, never matches")
            continue
        hits = [(p["ahn"][0] if p["ahn"] else None, p["id"], p["name"])
                for p in persons if all(t in p["name"] for t in toks[:2])]
        if len(hits) != 1:
            flag = "  <-- " + ("NO MATCH" if not hits else f"{len(hits)} MATCHES")
            if not hits: nomatch += 1
            else: multi += 1
        else:
            flag = ""
        print(f"  {nm!r:62} {str(toks[:2]):42} -> {[h[0] for h in hits]}{flag}")
        if len(hits) > 1:
            for h in hits:
                print(f"        ahn={h[0]} {h[1]} {h[2]!r}")
print(f"\nparent names matching >1 person: {multi}; matching 0 persons: {nomatch}")

# token-length casualties
print("\ntokens DROPPED by the len(t)>3 filter across all parentage parent names:")
drop = {}
for e in pe:
    for nm in (e.get("parents") or []):
        for t in nm.split():
            if len(t) <= 3:
                drop[t] = drop.get(t, 0) + 1
print(sorted(drop.items(), key=lambda x: -x[1]))

print("\nparent names with >2 surviving tokens (only toks[:2] is tested):")
for e in pe:
    for nm in (e.get("parents") or []):
        toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]
        if len(toks) > 2:
            print(f"  {nm!r:62} toks={toks}  tested={toks[:2]}  IGNORED={toks[2:]}")
