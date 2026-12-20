"""c8 skeptic probe: does score_deck.py REALLY route every agreement through
reading_engine._agrees, or is there a shadow comparator that would survive if
the engine's function were neutered?

Test A: monkeypatch reading_engine._agrees to a constant False, then run the
        scorer in-process.  If a single 'engine-agree' stays > 0, the number is
        NOT coming from the engine.
Test B: monkeypatch it to constant True.  If any stays < n (for answered cards),
        same conclusion.
Test C: recompute every row independently with a fresh RE._agrees and diff
        against the scorer's own --json rows.
"""
import io, json, os, sys, contextlib, importlib

WS = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(WS, "tools"))
sys.path.insert(0, os.path.join(WS, "scratch", "flashcards"))

READS = os.path.join(WS, "scratch", "flashcards", "synthetic_reads.json")
OUT = os.path.join(WS, "scratch", "_skeptic_c8_rows.json")


def run(patch=None):
    for m in ("score_deck", "reading_engine"):
        sys.modules.pop(m, None)
    import reading_engine as RE
    if patch is not None:
        RE._agrees = patch
    import score_deck
    assert score_deck.RE is RE, "scorer did not bind the module we patched"
    argv = sys.argv[:]
    sys.argv = ["score_deck.py", "--reads", READS, "--json", OUT]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            score_deck.main()
    finally:
        sys.argv = argv
    return buf.getvalue()


def allcards(text):
    for ln in text.splitlines():
        if ln.strip().startswith("ALL CARDS"):
            return ln.strip()
    return "(no ALL CARDS line)"


base = run()
print("BASELINE      :", allcards(base))
base_rows = json.load(open(OUT, encoding="utf-8"))["rows"]

false_out = run(lambda *a, **k: False)
print("PATCHED False :", allcards(false_out))
import re as _re
bad = [ln.strip() for ln in false_out.splitlines()
       if "engine-agree" in ln and not _re.search(r"engine-agree\s+0/", ln)]
print("  pools still showing a non-zero engine-agree:", len(bad))
for b in bad[:5]:
    print("   ", b)

true_out = run(lambda *a, **k: True)
print("PATCHED True  :", allcards(true_out))

# Test C -- independent recompute
for m in ("score_deck", "reading_engine"):
    sys.modules.pop(m, None)
import reading_engine as RE2
deck = json.load(open(os.path.join(WS, "scratch", "flashcards", "deck.json"),
                     encoding="utf-8"))
cards = {c["card_id"]: c for c in deck["cards"]}
raw = json.load(open(READS, encoding="utf-8"))
reads = raw["reads"] if "reads" in raw else raw
mismatch = 0
for r in base_rows:
    c = cards[r["card_id"]]
    v = reads.get(r["card_id"])
    ans = v is not None and str(v).strip() != ""
    mine = RE2._agrees(str(v) if ans else "", c["expect"], c["compare_mode"]) if ans else False
    mine_exact = (RE2._norm(str(v)) == RE2._norm(c["expect"])) if ans else False
    if mine != r["agrees"] or mine_exact != r["exact"]:
        mismatch += 1
        print("  DIFF", r["card_id"], r["expect"], repr(v), "scorer", r["agrees"],
              r["exact"], "independent", mine, mine_exact)
print("independent recompute rows:", len(base_rows), " mismatches:", mismatch)

# headline scan
print("\n--- lines that could be quoted as a single merged headline ---")
for ln in base.splitlines():
    s = ln.strip()
    if s.startswith("ALL CARDS") or "%" in s or s.lower().startswith("score"):
        print("  ", s)
os.remove(OUT)
