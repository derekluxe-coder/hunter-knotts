import json, sys
from pathlib import Path
ROOT = Path(r"C:\users\derek\hunter-knotts")
sys.path.insert(0, str(ROOT/"tools"))
import ow_calibrate as OC

deck = json.loads((ROOT/"scratch"/"flashcards"/"deck.json").read_text(encoding="utf-8"))
allids = ([c["card_id"] for c in deck["cards"]]
          + [c.get("card_id") for c in deck.get("dropped_cards",[]) if c.get("card_id")]
          + [c.get("card_id") for c in deck.get("dropped_on_provenance",[]) if c.get("card_id")])
allids = [i for i in allids if i]
print("all deck ids (shipped+dropped):", len(allids))
print("ids containing '_':", [i for i in allids if "_" in i])
print("any id that card_date() would call ink-only:",
      [i for i in allids if OC.card_date(i) >= OC.INK_ONLY_FROM])

# Adversarial: redirect the module constants at the deck and see if it scores.
OC.STEPS = ROOT/"scratch"/"flashcards"/"deck.json"
OC.CROPS = ROOT/"scratch"/"flashcards"/"cards"
try:
    got = OC.load_cards()
    print("\nload_cards() with STEPS/CROPS forced at the deck ->", len(got), "cards")
except Exception as e:
    print("\nload_cards() with STEPS/CROPS forced at the deck RAISED:",
          type(e).__name__, e)
