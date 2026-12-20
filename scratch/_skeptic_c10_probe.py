import json, sys
from pathlib import Path
ROOT = Path(r"C:\users\derek\hunter-knotts")
sys.path.insert(0, str(ROOT/"tools"))
import ow_calibrate as OC   # the real module, real constants

print("STEPS  =", OC.STEPS)
print("CROPS  =", OC.CROPS)
print("INK_ONLY_FROM =", repr(OC.INK_ONLY_FROM))

deck = json.loads((ROOT/"scratch"/"flashcards"/"deck.json").read_text(encoding="utf-8"))
cards = deck["cards"]
print("\ndeck cards:", len(cards))

# 1. would any deck card be LOADED by load_cards()?
loaded = {c["card"] for c in OC.load_cards()}
ids = [c["card_id"] for c in cards]
print("deck ids present in ow_calibrate.load_cards():", len(set(ids) & loaded))

# 2. does CROPS/(card_id + '.jpg') exist for any deck card?
exists = [i for i in ids if (OC.CROPS/(i+".jpg")).exists()]
print("deck ids whose CROPS/<id>.jpg exists:", len(exists))

# 3. the pool rule applied to every deck card id
pools = {}
for i in ids:
    d = OC.card_date(i)
    pool = "ink-only" if d >= OC.INK_ONLY_FROM else "transcript-derived"
    pools[pool] = pools.get(pool, 0) + 1
print("pool rule over the 57 deck ids:", pools)
print("sample card_date():", [(i, repr(OC.card_date(i))) for i in ids[:5]])

# 4. and where the deck's card files actually live
cf = {c["card_file"] for c in cards}
print("\ndeck card_file dirs:", sorted({Path(p).parent.as_posix() for p in cf}))
print("deck card files that exist on disk:",
      sum(1 for p in cf if (ROOT/"scratch"/"flashcards"/p).exists()), "/", len(cf))

# 5. do the deck's expects look English?
print("\nsample deck expects:", [c["expect"] for c in cards[:12]])
