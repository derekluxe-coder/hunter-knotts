"""Re-derive the Qwen tryout scorecard from its own journal.

The scorecard is a claim; the journal is the measurement. Part 2 of Derek's
16 Sep lane order says the tryout is DIRECTIONAL evidence, so the numbers it
rests on get checked before they are quoted anywhere else.
"""
import json
import pathlib

J = pathlib.Path("scratch/prep_de/qwen_tryout_16sep_journal_metrics.jsonl")
rows = [json.loads(l) for l in J.read_text(encoding="utf-8").splitlines() if l.strip()]

sets = {}
for r in rows:
    sets.setdefault(r["set"], []).append(r)


def block(name, rs):
    n = len(rs)
    ex = sum(1 for r in rs if r["exact"])
    ag = sum(1 for r in rs if r["agrees"])
    cs = sum(r["char_sim"] for r in rs) / n
    wa = sum(r["word_acc"] for r in rs) / n
    print(f"{name:16s} n={n:3d}  exact {ex}/{n}  agree {ag}/{n}  "
          f"char-sim {cs:.3f}  word-acc {wa:.3f}")
    return n, ex, ag


print("=== per set, recomputed from the journal ===")
for k in sorted(sets):
    block(k, sets[k])

print()
print("=== all rows ===")
block("ALL(50)", rows)

# The scorecard's table omits A_note; its ALL line says /50. Check both readings.
tabled = [r for r in rows if r["set"] in ("A_certified", "B_controls", "C_engine_bands")]
print()
print("=== the three tabled sets only (scorecard's table rows) ===")
block("TABLED(45)", tabled)

print()
print(f"total measured spend : ${sum(r['cost'] for r in rows):.4f}")
print(f"max single item cost : ${max(r['cost'] for r in rows):.5f}")
b = sets["B_controls"]
c = sets["C_engine_bands"]
print(f"word-card set B cost : avg ${sum(r['cost'] for r in b)/len(b):.5f} "
      f"max ${max(r['cost'] for r in b):.5f}")
print(f"band set C cost      : avg ${sum(r['cost'] for r in c)/len(c):.5f} "
      f"max ${max(r['cost'] for r in c):.5f}")

print()
print("NOTE: the journal carries no model id and no per-item timestamp, so it")
print("cannot itself prove WHICH model answered. That is exactly the gap")
print("ow_reader.py's provenance + substitution guard has to close.")
