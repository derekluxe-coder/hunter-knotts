import json, sys
sys.setrecursionlimit(100000)
exec(open("scratch/_skeptic_filter_probe.py").read().split("for fn in")[0])

P = extract("deploy/main/index.html")
have = {p["ahn"] for p in P}


def drawn_set(ahns):
    byA = set(ahns)
    pos = set()

    def layout(x):
        if x not in byA:
            return
        layout(x * 2)
        layout(x * 2 + 1)
        pos.add(x)

    layout(1)
    return pos


base = drawn_set(have)
print("baseline: cards=%d drawn=%d" % (len(have), len(base)))

# find a hole: an ahn A absent whose parent slot 2A is also absent
cands = []
for a in sorted(have):
    for parent in (a * 2, a * 2 + 1):
        if parent not in have:          # parent slot empty
            for gp in (parent * 2, parent * 2 + 1):
                if gp not in have:
                    cands.append((a, parent, gp))
                    break
        if len(cands) >= 3:
            break
    if len(cands) >= 3:
        break

for child, hole, gp in cands:
    test = set(have) | {gp}
    d = drawn_set(test)
    print("add card at ahn %d (its child slot %d is EMPTY, grandchild %d present): "
          "cards=%d drawn=%d  -> new card drawn? %s"
          % (gp, hole, child, len(test), len(d), gp in d))
    test2 = set(have) | {hole}
    d2 = drawn_set(test2)
    print("   control: add at ahn %d (chain intact): cards=%d drawn=%d -> drawn? %s"
          % (hole, len(test2), len(d2), hole in d2))
