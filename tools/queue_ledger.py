#!/usr/bin/env python3
"""queue_ledger.py — the definition-of-done ledger (progress-gate v2's spine).

A slot closes ONLY through a registered document id or a logged negative id —
never through narration. This tool validates every closure against the live
record before it enters the ledger, so the Stop gate can trust the ledger
instead of trusting prose.

    python tools/queue_ledger.py seed                 # rebuild open-slot list
                                                      #   from growth_queue.py
    python tools/queue_ledger.py close --slot 128 --via E0312   # FILLED by event
    python tools/queue_ledger.py close --slot 96 --via N047     # CLOSED by negative
    python tools/queue_ledger.py block --slot 84 --via ID013    # BLOCKED by identity
    python tools/queue_ledger.py show

Writes record/queue_ledger.json atomically. Derived structure + validated
movements; `seed` preserves movement history and closed slots.
"""

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "record"
OUT = REC / "queue_ledger.json"
PY = sys.executable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atomic_json import write_atomic  # noqa: E402


def load_ledger():
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"generated": None, "open_slots": [], "movements": [],
                "closed_slots": []}


def seed():
    p = subprocess.run([PY, str(ROOT / "tools" / "growth_queue.py"), "--json"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120, cwd=str(ROOT))
    if p.returncode != 0:
        print("REFUSED: growth_queue.py failed:\n" + p.stderr[:400]); return 2
    q = json.loads(p.stdout)
    led = load_ledger()
    closed = {m["slot"] for m in led.get("movements", [])}
    led["open_slots"] = [s for s in q.get("empty_slots", []) if s["slot"] not in closed]
    led["closed_slots"] = sorted(closed)
    led["generated"] = dt.datetime.now().isoformat(timespec="seconds")
    led["summary_note"] = ("a slot closes only via a registered event id or a "
                           "logged negative id, validated against record/ at "
                           "close time (progress-gate v2 reads movements)")
    write_atomic(OUT, led, indent=1)
    print(f"queue ledger seeded: {len(led['open_slots'])} open, "
          f"{len(led['closed_slots'])} closed, "
          f"{len(led.get('movements', []))} movement(s) in history")
    return 0


def _id_exists(kind, ident):
    name = {"event": "events.json", "negative": "negatives.json",
            "identity": "identities.json"}[kind]
    try:
        data = json.loads((REC / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, f"record/{name} unreadable"
    key = {"event": "event_id", "negative": "negative_id",
           "identity": "identity_id"}[kind]
    return any(str(x.get(key, "")) == ident for x in data), None


def close(action, slot, via):
    led = load_ledger()
    if via.startswith("E"):
        kind = "event"
    elif via.startswith("N") and via[1:].isdigit():
        kind = "negative"
    elif via.startswith("ID"):
        kind = "identity"
    else:
        print(f"REFUSED: --via must be an event id (E....), negative id (N...) "
              f"or identity id (ID...) — got {via!r}"); return 2
    ok, err = _id_exists(kind, via)
    if not ok:
        why = err or f"{via} does not exist in the record"
        print(f"REFUSED: {why}. A slot never closes on narration — register the "
              f"document/negative first, then close."); return 2
    if action == "close":
        action_word = "CLOSED" if kind == "negative" else "FILLED"
    else:
        action_word = "BLOCKED"
    movement = {"slot": slot, "action": action_word, "via": via, "kind": kind,
                "ts": dt.datetime.now().isoformat(timespec="seconds"),
                "ts_epoch": dt.datetime.now().timestamp()}
    led.setdefault("movements", []).append(movement)
    led["open_slots"] = [s for s in led.get("open_slots", []) if s["slot"] != slot]
    led["closed_slots"] = sorted({m["slot"] for m in led["movements"]})
    write_atomic(OUT, led, indent=1)
    print(f"slot {slot} {action_word} via {via} ({kind}) — recorded in the ledger")
    return 0


def show():
    led = load_ledger()
    if not led.get("generated"):
        print("queue ledger not seeded yet — run: python tools/queue_ledger.py seed")
        return 1
    print(f"queue ledger ({led['generated']}): "
          f"{len(led.get('open_slots', []))} open | "
          f"{len(led.get('closed_slots', []))} closed | "
          f"{len(led.get('movements', []))} movements")
    for m in led.get("movements", [])[-10:]:
        print(f"  {m['ts']}  slot {m['slot']:>4} {m['action']:<7} via {m['via']}")
    return 0


def main():
    args = sys.argv[1:]
    if not args or args[0] == "seed":
        return seed()
    if args[0] == "show":
        return show()
    if args[0] in ("close", "block"):
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("--slot", type=int, required=True)
        ap.add_argument("--via", required=True)
        a = ap.parse_args(args[1:])
        return close(args[0], a.slot, a.via)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
