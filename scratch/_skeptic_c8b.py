"""c8 skeptic probe B: score_deck.py line 138 is a LOCAL copy of the engine's
prefix rule (reading_engine.py:229), used to label which branch granted a
non-exact agreement.  Does that copy ever disagree with the branch the engine
actually took?

Independent method: sys.settrace records the LINE INSIDE reading_engine._agrees
that produced the True.  No re-implementation on my side.
"""
import json, os, sys

WS = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(WS, "tools"))
import reading_engine as RE

SRC = os.path.abspath(RE.__file__)
LINE_PREFIX, LINE_EDIT, LINE_DIGIT, LINE_CAP = 230, 231, 224, 228
hits = []


def tracer(frame, event, arg):
    if frame.f_code.co_name != "_agrees":
        return None
    if event == "call":
        return tracer
    if event == "line":
        hits.append(frame.f_lineno)
    return tracer


def engine_branch(read, expect, mode):
    global hits
    hits = []
    sys.settrace(tracer)
    try:
        v = RE._agrees(read, expect, mode)
    finally:
        sys.settrace(None)
    last = hits[-1] if hits else None
    return v, last


def scorer_driver(read, expect):
    """verbatim from score_deck.py lines 136-141"""
    nread, nexp = RE._norm(read), RE._norm(expect)
    if nexp.startswith(nread[:4]) or nread.startswith(nexp[:4]):
        return "4-char prefix"
    return "<=2 letter edit tolerance"


deck = json.load(open(os.path.join(WS, "scratch", "flashcards", "_deck_run1.json"), encoding="utf-8"))
cases = 0
nonexact = 0
mismatch = 0
for c in deck["cards"]:
    e = c["expect"]
    mode = c["compare_mode"]
    cands = {e, e.lower(), e.upper(), e[:4], e[:2], e[:1], e + "x", e[:-1] + "x",
             "x" + e[1:], e[:-2] + "zz", "Brunner", "1848", "", "  ", "?", e + " ",
             e.replace("a", "e"), e[::-1]}
    for r in cands:
        cases += 1
        answered = r is not None and str(r).strip() != ""
        agrees, line = (engine_branch(r, e, mode) if answered else (False, None))
        exact = (RE._norm(r) == RE._norm(e)) if answered else False
        if agrees and not exact:
            nonexact += 1
            label = scorer_driver(r, e)
            truth = {LINE_PREFIX: "4-char prefix", LINE_EDIT: "<=2 letter edit tolerance",
                     LINE_DIGIT: "digit-exact", LINE_CAP: "capital-initial"}.get(line, f"line {line}")
            if label != truth:
                mismatch += 1
                if mismatch <= 10:
                    print("  MISLABEL expect=%r read=%r mode=%s  scorer says %r, engine branch %r"
                          % (e, r, mode, label, truth))
print("cases tried            :", cases)
print("non-exact agreements   :", nonexact)
print("driver-label mismatches:", mismatch)

# does the deck contain any card the local copy would get wrong by construction?
import collections
print("compare_mode census    :", collections.Counter(c["compare_mode"] for c in deck["cards"]))
print("digit-expect cards     :", sum(1 for c in deck["cards"] if RE._norm(c["expect"]).isdigit()))

# synthetic 'capital' card -> the branch the local copy cannot see
v, ln = engine_branch("Anna Maria", "A", "capital")
print("capital-mode probe     : _agrees('Anna Maria','A','capital') =", v,
      "engine branch line", ln, "| scorer would label:", scorer_driver("Anna Maria", "A"))
