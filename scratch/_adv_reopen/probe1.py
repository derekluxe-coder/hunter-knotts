import json, os, sys, tempfile, subprocess, copy
from pathlib import Path
ROOT = Path(r"C:\users\derek\hunter-knotts")
sys.path.insert(0, str(ROOT / "tools"))
import queue_ledger as ql

tmp = Path(tempfile.mkdtemp(prefix="adv_ql_"))
(tmp / "record").mkdir()
ql.REC = tmp / "record"
ql.OUT = ql.REC / "queue_ledger.json"
json.dump([{"event_id": "E0900"}], open(ql.REC / "events.json", "w"))

# synthetic growth_queue: slots 10,11,12 empty
EMPTY = [{"slot": 10, "gen": 1}, {"slot": 11, "gen": 1}, {"slot": 12, "gen": 1}]
def fake_run(cmd, **kw):
    class P: pass
    p = P(); p.returncode = 0
    p.stdout = json.dumps({"empty_slots": EMPTY}); p.stderr = ""
    return p
ql.subprocess.run = fake_run

def ledger(): return json.loads(ql.OUT.read_text(encoding="utf-8"))
def opens(): return [s["slot"] for s in ledger().get("open_slots", [])]

print("--- seed ---"); ql.seed()
print("open:", opens(), "closed:", ledger()["closed_slots"])
print("--- close 11 ---"); ql.close("close", 11, "E0900")
print("open:", opens(), "closed:", ledger()["closed_slots"])
print("--- reopen 11 ---"); ql.reopen(11, "the cited event names the wrong person entirely")
L = ledger()
print("open:", opens(), "closed:", L["closed_slots"])
print("!! slot 11 in open_slots?", 11 in opens(), " in closed_slots?", 11 in L["closed_slots"])
print("--- show() output right after reopen, BEFORE seed ---")
ql.show()
print("--- seed again ---"); ql.seed()
print("open:", opens(), "closed:", ledger()["closed_slots"])

print()
print("=== CHAIN TAIL TRUNCATION ===")
L = ledger()
print("movements:", [(m["slot"], m["action"]) for m in L["movements"]])
print("verify full:", ql.verify_chain(L))
T = copy.deepcopy(L); T["movements"] = T["movements"][:-1]   # drop the REOPENED
print("after dropping the LAST (REOPENED) movement:", ql.verify_chain(T))
print("  -> shut_slots now says slot 11 is shut again:", 11 in ql.shut_slots(T["movements"]))
T2 = copy.deepcopy(L); T2["movements"] = []
print("after dropping ALL movements:", ql.verify_chain(T2))

print()
print("=== TYPE: movement slot stored as STRING ===")
L = ledger()
L["movements"].append({"slot": "12", "action": "FILLED", "via": "E0900", "kind": "event",
                       "ts": "2026-09-18T00:00:00", "ts_epoch": 1.0})
L["movements"][-1]["chain"] = ql._chain_next(L["movements"][-2]["chain"], L["movements"][-1])
ql.write_atomic(ql.OUT, L, indent=1)
print("shut_slots:", sorted(map(str, ql.shut_slots(L["movements"]))))
print("seed with a string-slot movement:"); ql.seed()
print("open after seed:", opens(), "closed:", ledger()["closed_slots"])
print("  -> slot 12 still listed OPEN even though a FILLED movement exists for it:", 12 in opens())
print("reopen 12 (int) ->", ql.reopen(12, "this reopen should find the string-slot movement"))
print("TMPDIR (left in place):", tmp)
