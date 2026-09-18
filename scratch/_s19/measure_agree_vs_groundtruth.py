"""Measure tools/agree.py against an INDEPENDENTLY hand-labelled set.

Why this is the test that counts: agree.py's own selftest was built from pairs
the orchestrator had already judged by hand, so it can only prove the code
agrees with its author. scratch/_s19/groundtruth.json was hand-classified by a
separate agent that had never seen agree.py, over 83 cross-family pairs. That is
a real external check.

The two questions, in priority order:

  1 SAFETY - does agree.py ever claim AGREE on a pair a human called DIFFERENT
    or ONE_SIDED? A false agreement puts a wrong ancestor in the tree. This
    number must be ZERO; anything else means the tool must not be trusted.
  2 OVER-BLOCKING - does it declare DISAGREE on pairs a human called SAME? That
    is crying wolf, which is how a check gets ignored.

Their vocabulary vs ours is not one-to-one and that is deliberate on both sides.
They asked "do the two readers MEAN the same thing"; agree.py asks "what has
been ESTABLISHED". A band where both readers agree but both hedge a cell is
SAME to them and PARTIAL to us, and both answers are correct. So this harness
scores the two SAFETY questions exactly, and reports the rest as a matrix to be
read rather than as a single accuracy figure that would hide the distinction.
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import agree  # noqa: E402

G = json.load(open(os.path.join(ROOT, "scratch", "_s19", "groundtruth.json"), encoding="utf-8"))
pairs = G["pairs"]

matrix = collections.defaultdict(collections.Counter)
unsafe = []          # claimed AGREE where a human saw a conflict or one witness
crywolf = []         # claimed DISAGREE where a human saw agreement
value_on_conflict = []

for p in pairs:
    ans = p["answers"]
    if len(ans) < 2:
        continue
    a, b = ans[0]["answer"], ans[1]["answer"]
    r = agree.compare(a, b)
    got, want = r["overall"], p["hand_verdict"]
    matrix[want][got] += 1
    if want in ("DIFFERENT", "ONE_SIDED") and got == "AGREE":
        unsafe.append((p["pair_id"], want, a, b, r["agreed_values"]))
    if want == "SAME" and got == "DISAGREE":
        crywolf.append((p["pair_id"], a, b, p.get("hand_reason", "")))
    if want == "DIFFERENT" and r["agreed_values"]:
        value_on_conflict.append((p["pair_id"], r["agreed_values"]))

print("=" * 78)
print("agree.py  VS  83 INDEPENDENTLY HAND-LABELLED PAIRS")
print("=" * 78)
order = ["AGREE", "CONTAINED", "PARTIAL", "AGREE_UNRESOLVED", "DISAGREE", "EMPTY"]
print(f"\n{'hand verdict':20} n   " + "  ".join(f"{o[:9]:>9}" for o in order))
for want in ("SAME", "DIFFERENT", "ONE_SIDED", "BOTH_UNRESOLVED"):
    row = matrix[want]
    n = sum(row.values())
    print(f"  {want:18} {n:3}   " + "  ".join(f"{row[o]:>9}" for o in order))

print("\n" + "-" * 78)
print(f"1. SAFETY — AGREE claimed on a DIFFERENT or ONE_SIDED pair: {len(unsafe)}")
print("   (MUST BE ZERO. a false agreement is a wrong ancestor)")
for pid, want, a, b, v in unsafe:
    print(f"     !! {pid}  (human said {want})")
    print(f"        a={a[:100]!r}")
    print(f"        b={b[:100]!r}")
    print(f"        claimed: {v}")

print(f"\n2. OVER-BLOCKING — DISAGREE claimed on a pair a human called SAME: {len(crywolf)}")
for pid, a, b, why in crywolf:
    print(f"     -- {pid}")
    print(f"        a={a[:95]!r}")
    print(f"        b={b[:95]!r}")
    print(f"        human: {why[:150]}")

print(f"\n3. values claimed from pairs a human called DIFFERENT: {len(value_on_conflict)}")
print("   (not automatically wrong - a multi-cell band can agree on some cells")
print("    and conflict on another - but every one needs to be justified)")
for pid, v in value_on_conflict[:12]:
    print(f"     {pid}: {v[:6]}")

tot = sum(sum(m.values()) for m in matrix.values())
print(f"\nscored {tot} pairs")
sys.exit(1 if unsafe else 0)
