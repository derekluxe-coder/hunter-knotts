"""The case reopen was BUILT for: a WRONG closure that put a person on the chart.
growth_queue then does NOT list the slot as empty. Where does the slot live?"""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(r"C:\users\derek\hunter-knotts")
sys.path.insert(0, str(ROOT / "tools"))
import queue_ledger as ql

tmp = Path(tempfile.mkdtemp(prefix="adv_ql3_"))
(tmp / "record").mkdir()
ql.REC = tmp / "record"; ql.OUT = ql.REC / "queue_ledger.json"
json.dump([{"event_id": "E0900"}], open(ql.REC / "events.json", "w"))

# slot 11 starts EMPTY; after the (wrong) closure a person occupies it, so
# growth_queue stops reporting it as empty -- exactly the real-world sequence.
STATE = {"empty": [{"slot": 10}, {"slot": 11}, {"slot": 12}]}
def fake_run(cmd, **kw):
    class P: pass
    p = P(); p.returncode = 0
    p.stdout = json.dumps({"empty_slots": STATE["empty"]}); p.stderr = ""
    return p
ql.subprocess.run = fake_run

def L(): return json.loads(ql.OUT.read_text(encoding="utf-8"))
def opens(): return [s["slot"] for s in L().get("open_slots", [])]

ql.seed()
ql.close("close", 11, "E0900")
STATE["empty"] = [{"slot": 10}, {"slot": 12}]      # a person now sits in 11
print("\n--- the wrong closure is discovered; reopen it ---")
ql.reopen(11, "the cited event names the wrong Johann; this closure was wrong")
print("\nafter reopen:  open_slots", opens(), " closed_slots", L()["closed_slots"])
print("--- run seed exactly as reopen told you to ---")
ql.seed()
d = L()
print("after seed :  open_slots", [s['slot'] for s in d['open_slots']],
      " closed_slots", d["closed_slots"])
print("\n>>> slot 11 in open_slots? ", 11 in [s['slot'] for s in d['open_slots']])
print(">>> slot 11 in closed_slots?", 11 in d["closed_slots"])
print(">>> show():"); ql.show()
print("\nany durable trace that slot 11 is reopened-but-occupied, outside the "
      "movement log? keys:", sorted(d.keys()))

print("\n--- and it stays that way forever: reopen again? ---")
print("rc =", ql.reopen(11, "trying again because nothing came back to the queue"))
print("TMPDIR:", tmp)
