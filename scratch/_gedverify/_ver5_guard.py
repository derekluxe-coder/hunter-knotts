# -*- coding: utf-8 -*-
import json, re
E = json.load(open('record/events.json', encoding='utf-8'))
quotes = [(e.get("id"), e.get("quote") or "") for e in E]
print("events=%d  with-quote=%d" % (len(E), sum(1 for i, q in quotes if q)))

givens = {"P0175/P0176": "Walker)", "P0044/P0045": "Knott(s)",
          "P0193": "[James]", "P0196": "[Sherry?]", "P0010": "Sr."}

print("\n(A) LINE 330 GUARD: how many quotes literally CONTAIN the _given string?")
for who, g in givens.items():
    lit = [i for i, q in quotes if g in q]
    print("   %-11s _given=%-10r  quotes containing it literally: %d  %s"
          % (who, g, len(lit), lit[:5]))

print("\n(B) the finding's number, reproduced WITHOUT the guard (pattern vs every quote):")
pat = "[James]" + r"in\b"
noguard = [i for i, q in quotes if re.search(pat, q)]
print("   pattern %r matches %d quotes when the guard is ignored" % (pat, len(noguard)))
esc = [i for i, q in quotes if re.search(re.escape("[James]") + r"in\b", q)]
print("   escaped pattern matches %d quotes" % len(esc))
print("\n(C) the same pattern applied ONLY to quotes the guard would let through:")
gated = [i for i, q in quotes if "[James]" in q and re.search(pat, q)]
print("   guard-gated matches: %d  %s" % (len(gated), gated))

print("\n(D) does the unbalanced pattern raise at COMPILE time regardless of subject?")
for g in ("Walker)", "Knott(s)", "[James]", "[Sherry?]", "Sr."):
    try:
        re.compile(g + r"in\b"); print("   %-10r -> compiles" % (g + r"in\b"))
    except re.error as ex:
        print("   %-10r -> re.error: %s" % (g + r"in\b", ex))

print("\n(E) the finding's proposed reword, tested:")
for nm in ("Josephine (Walker) Waits", "Josephine Waits (Walker)",
           "Josephine Waits (née Walker)", "Anna Eades (b. Walker)"):
    gg = nm.split(",")[0].split()[-1]
    nee = ("née" in nm or "nee " in nm)
    try:
        re.compile(gg + r"in\b"); st = "compiles"
    except re.error as ex:
        st = "re.error: %s" % ex
    print("   %-30r _given=%-10r nee-tier=%-5s pattern-> %s" % (nm, gg, nee, st))
