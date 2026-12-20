import json, sys, time, tempfile, os
from pathlib import Path
ROOT = Path(r"C:\users\derek\hunter-knotts")

print("=== real ledger movements, FULL keys (read-only) ===")
led = json.load(open(ROOT / "record" / "queue_ledger.json", encoding="utf-8"))
for m in led["movements"]:
    print(" ", json.dumps(m))

print()
print("=== GATE: does a reopen+reclose of an OLD id buy a clean stop? ===")
sys.path.insert(0, str(ROOT / ".claude" / "hooks"))
import importlib.util
spec = importlib.util.spec_from_file_location(
    "pg", ROOT / ".claude" / "hooks" / "progress_gate_v2.py")
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)

tmp = Path(tempfile.mkdtemp(prefix="adv_gate_"))
base = time.time() - 60          # session baseline: one minute ago
now = time.time()
fake = {"movements": [
    # closed days ago, in an EARLIER session
    {"slot": 98, "action": "FILLED", "via": "E0332", "ts_epoch": base - 86400,
     "ts": "2026-09-17T01:00:00"},
    # this session: reopen (filtered) ...
    {"slot": 98, "action": "REOPENED", "via": "E0332", "ts_epoch": now - 10,
     "ts": "2026-09-18T02:00:00"},
    # ... then re-close with the SAME OLD id, no new work, no --since
    {"slot": 98, "action": "FILLED", "via": "E0332", "ts_epoch": now - 5,
     "ts": "2026-09-18T02:00:05"},
]}
p = tmp / "ql.json"
p.write_text(json.dumps(fake), encoding="utf-8")
pg.LEDGER = p
moved = pg.movements_since(base)
print("gate sees", len(moved), "progress movement(s):",
      [(m["slot"], m["action"], m["via"]) for m in moved])
print("  -> gate would ALLOW the stop:", bool(moved))

print()
print("=== GATE: reopen ALONE ===")
fake2 = {"movements": [
    {"slot": 98, "action": "FILLED", "via": "E0332", "ts_epoch": base - 86400},
    {"slot": 98, "action": "REOPENED", "via": "E0332", "ts_epoch": now - 10},
]}
p2 = tmp / "ql2.json"; p2.write_text(json.dumps(fake2), encoding="utf-8")
pg.LEDGER = p2
print("gate sees", len(pg.movements_since(base)), "-> blocks. good.")

print()
print("=== GATE: plain DUPLICATE close, no reopen at all (pre-existing?) ===")
fake3 = {"movements": [
    {"slot": 98, "action": "FILLED", "via": "E0332", "ts_epoch": base - 86400},
    {"slot": 98, "action": "FILLED", "via": "E0332", "ts_epoch": now - 5},
]}
p3 = tmp / "ql3.json"; p3.write_text(json.dumps(fake3), encoding="utf-8")
pg.LEDGER = p3
print("gate sees", len(pg.movements_since(base)), "-> allows. (so reopen is not the origin)")

print()
print("=== daily_check: does a reopen+reclose clear the 'no movement today' warn? ===")
PA = ("FILLED", "CLOSED", "CONCLUDED", "BLOCKED")
todays = [m for m in fake["movements"] if str(m.get("ts", "")).startswith("2026-09-18")]
print("todays:", [(m["action"]) for m in todays])
print("moved counted:", sum(1 for m in todays if m.get("action") in PA))

print()
print("=== show() on a movement with no 'ts' key ===")
sys.path.insert(0, str(ROOT / "tools"))
import queue_ledger as ql
ql.OUT = tmp / "noTs.json"
(tmp / "noTs.json").write_text(json.dumps(
    {"generated": "x", "open_slots": [], "closed_slots": [98],
     "movements": [{"slot": 98, "action": "FILLED", "via": "E0332",
                    "ts_epoch": 1.0}]}), encoding="utf-8")
try:
    ql.show()
except Exception as e:
    print("  show() CRASHED:", type(e).__name__, e)
print("TMPDIR:", tmp)
