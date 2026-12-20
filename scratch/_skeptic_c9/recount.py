"""Independent recomputation of the c9 tallies. Does NOT import score_deck.py.
Reads the deck + the synthetic reads directly and applies reading_engine._agrees
and reading_engine._norm itself.
"""
import json, os, sys
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import reading_engine as RE

FC = os.path.join(ROOT, "scratch", "flashcards")
deckpath = os.path.join(FC, "deck.json")
if not os.path.exists(deckpath):
    deckpath = os.path.join(FC, "_deck_run1.json")
deck = json.load(open(deckpath, encoding="utf-8"))
reads = json.load(open(os.path.join(FC, "synthetic_reads.json"), encoding="utf-8"))["reads"]

n = len(deck["cards"])
answered = agree = exact = notexact = shortagree = shorttotal = 0
short_agree_rows = []
short_nonagree_rows = []
for c in deck["cards"]:
    raw = reads.get(c["card_id"])
    ans = raw is not None and str(raw).strip() != ""
    if ans:
        answered += 1
    a = RE._agrees(str(raw), c["expect"], c["compare_mode"]) if ans else False
    e = (RE._norm(str(raw)) == RE._norm(c["expect"])) if ans else False
    s = ans and len(RE._norm(str(raw))) < 3
    agree += a
    exact += e
    shorttotal += s
    if a and not e:
        notexact += 1
        if s:
            shortagree += 1
            short_agree_rows.append((c["card_id"], c["expect"], raw))
    if s and not a:
        short_nonagree_rows.append((c["card_id"], c["expect"], raw))

print("deck file used :", deckpath)
print("cards          :", n, " unique ids:", len(set(x["card_id"] for x in deck["cards"])))
print("answered       :", answered)
print("engine-agree   : %d/%d" % (agree, n))
print("exact          : %d/%d" % (exact, n))
print("agree NOT exact:", notexact)
print("  ...of those, read <3 normalised chars:", shortagree)
print("short reads total (agreeing or not) :", shorttotal)
print("short reads that did NOT agree      :", short_nonagree_rows)
print("short-read agreements               :", short_agree_rows)
print("subset check (8 short in the 24?)   :", shortagree, "of", notexact,
      "->", "SUBSET OK" if shortagree <= notexact else "NOT A SUBSET")
