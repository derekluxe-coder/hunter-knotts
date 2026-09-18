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
    python tools/queue_ledger.py reopen --slot 98 --reason "..."  # UNDO a closure
    python tools/queue_ledger.py show

A closure is undone by a COMPENSATING movement, never by deleting one: the
movements are hash-chained, so history cannot be rewritten. `reopen` appends a
REOPENED movement and both `seed` and `close` derive the open/closed sets from
each slot's LATEST movement. Reopening the ledger does NOT remove a person from
the chart — if one still occupies the slot, reopen says so.

Writes record/queue_ledger.json atomically. Derived structure + validated
movements; `seed` preserves movement history and closed slots.
"""

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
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


CLOSING_ACTIONS = ("FILLED", "CLOSED", "CONCLUDED", "BLOCKED")
REOPEN_ACTION = "REOPENED"


def shut_slots(movements):
    """The slots that are currently SHUT, from each slot's LATEST movement.

    18 Sep 2026. This used to be `{m["slot"] for m in movements}` — "any
    movement at all means shut" — which is why the ledger had no reopen and a
    wrong closure was permanent: a compensating movement could only ever make
    the slot look MORE closed. The hash chain forbids deleting history, so an
    undo has to be a new movement, and that only works if the LAST movement for
    a slot is what counts. Both seed() and close() read this one function, so
    they can never drift apart — a reopened slot reappearing in the work queue
    and then silently vanishing at the next seed was the specific failure this
    is written to prevent.
    """
    latest = {}
    for m in movements or []:
        slot = m.get("slot")
        if slot is not None:
            latest[slot] = m          # movements are append-only and in order
    return {slot for slot, m in latest.items()
            if m.get("action") != REOPEN_ACTION}


def seed():
    p = subprocess.run([PY, str(ROOT / "tools" / "growth_queue.py"), "--json"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120, cwd=str(ROOT))
    if p.returncode != 0:
        print("REFUSED: growth_queue.py failed:\n" + p.stderr[:400]); return 2
    q = json.loads(p.stdout)
    led = load_ledger()
    closed = shut_slots(led.get("movements", []))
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
            "identity": "identities.json",
            "conclusion": "conclusions.json"}[kind]
    try:
        data = json.loads((REC / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, f"record/{name} unreadable"
    key = {"event": "event_id", "negative": "negative_id",
           "identity": "identity_id",
           "conclusion": "conclusion_id"}[kind]
    row = next((x for x in data if str(x.get(key, "")) == ident), None)
    if row is None:
        return False, None
    # 17 Sep 2026: a GRADED CONCLUSION is the fourth way to close a slot, and
    # existing is not enough for it - it must still be WELL-FORMED at the
    # moment of closing (>= 2 registered documents, an alternative excluded
    # with a reason, a substantive argument, a falsifier). tools/conclude.py
    # owns that definition; the ledger refuses to close on a malformed one so a
    # conclusion cannot be weakened after the slot has shut.
    if kind == "conclusion":
        if row.get("withdrawn"):
            return False, f"{ident} has been withdrawn"
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import conclude
            known = {x.get("image") for x in json.loads(
                (REC / "sources.json").read_text(encoding="utf-8"))
                if isinstance(x, dict)}
            problems = conclude.validate_one(row, known)
            if problems:
                return False, problems[0]
        except Exception as e:  # never let a helper import block a real close
            return False, f"{ident} could not be validated ({e})"
    return True, None


def _chain_next(prev: str, movement: dict) -> str:
    """Tamper-evident chain: each movement seals the previous hash. Rewriting
    or deleting history breaks verification (Deterministic-Control-Plane
    recipe, adapted)."""
    payload = {k: v for k, v in movement.items() if k != "chain"}
    return hashlib.sha256(
        (prev + json.dumps(payload, sort_keys=True, ensure_ascii=False))
        .encode("utf-8")).hexdigest()


def verify_chain(ledger) -> str:
    prev = ""
    for i, m in enumerate(ledger.get("movements", [])):
        want = m.get("chain")
        calc = _chain_next(prev, m)
        if want != calc:
            return (f"CHAIN BREAK at movement {i} ({m.get('slot')}/{m.get('via')}): "
                    f"recorded {str(want)[:12]}, computed {calc[:12]} — history "
                    f"was rewritten or forged")
        prev = calc
    return f"chain intact over {len(ledger.get('movements', []))} movement(s)"


def close(action, slot, via, session=None, since=None):
    led = load_ledger()
    if via.startswith("E"):
        kind = "event"
    elif via.startswith("N") and via[1:].isdigit():
        kind = "negative"
    elif via.startswith("ID"):
        kind = "identity"
    elif via.startswith("GC") and via[2:].isdigit():
        kind = "conclusion"
    else:
        print(f"REFUSED: --via must be an event id (E....), negative id (N...), "
              f"identity id (ID...) or graded-conclusion id (GC...) — "
              f"got {via!r}"); return 2
    ok, err = _id_exists(kind, via)
    if not ok:
        why = err or f"{via} does not exist in the record"
        print(f"REFUSED: {why}. A slot never closes on narration — register the "
              f"document/negative first, then close."); return 2
    if since is not None:
        # id-recycling guard: the record file carrying the via-id must have
        # been touched THIS session (mtime after the baseline). An id minted
        # days ago cannot close tonight's slot without new work.
        name = {"event": "events.json", "negative": "negatives.json",
                "identity": "identities.json",
                "conclusion": "conclusions.json"}[kind]
        try:
            mtime = (REC / name).stat().st_mtime
        except OSError:
            mtime = 0.0
        if mtime < since:
            print(f"REFUSED: {via} predates this session (record/{name} "
                  f"unchanged since before the baseline). Close a slot with "
                  f"work THIS session produced, not an old id."); return 2
    if action == "close":
        action_word = {"negative": "CLOSED", "conclusion": "CONCLUDED"}.get(
            kind, "FILLED")
    else:
        action_word = "BLOCKED"
    movement = {"slot": slot, "action": action_word, "via": via, "kind": kind,
                "ts": dt.datetime.now().isoformat(timespec="seconds"),
                "ts_epoch": dt.datetime.now().timestamp()}
    if session:
        movement["session"] = session
    prev_chain = (led.get("movements") or [{}])[-1].get("chain", "") \
        if led.get("movements") else ""
    movement["chain"] = _chain_next(prev_chain, movement)
    led.setdefault("movements", []).append(movement)
    led["open_slots"] = [s for s in led.get("open_slots", []) if s["slot"] != slot]
    led["closed_slots"] = sorted(shut_slots(led["movements"]))
    write_atomic(OUT, led, indent=1)
    print(f"slot {slot} {action_word} via {via} ({kind}) — recorded in the ledger")
    return 0


def reopen(slot, reason, session=None):
    """Undo a closure with a COMPENSATING movement — never a deletion.

    Written 18 Sep 2026 because the ledger had no way back. NEXT_SESSION
    section 7: "tools/queue_ledger.py HAS NO REOPEN OR UNCLOSE, so a closure is
    IRREVERSIBLE ... a wrong closure would remove a genuinely open ancestor
    slot from the work queue permanently and silently, while putting nobody on
    the chart." The movements are hash-chained, so history is never rewritten:
    this appends a new REOPENED movement that the derivation above honours.

    What this does NOT do, stated plainly because the gap is the dangerous
    part: reopening a slot in the ledger does not remove anyone from the chart.
    If the closure had put a person in that slot, they are still there, and
    growth_queue.py will not list the slot as empty — so `seed` cannot restore
    it to the work queue until the person is withdrawn from record/. That case
    is detected and reported below rather than left to be discovered later.
    """
    reason = (reason or "").strip()
    if len(reason) < 12:
        print("REFUSED: --reason must say WHY, in words. Reopening a slot is a "
              "correction to the record's definition of done and the reason is "
              "the only thing that explains it later."); return 2
    led = load_ledger()
    movements = led.get("movements", [])
    mine = [m for m in movements if m.get("slot") == slot]
    if not mine:
        print(f"REFUSED: slot {slot} has no movement to reopen — it was never "
              f"closed, so it is already open."); return 2
    if mine[-1].get("action") == REOPEN_ACTION:
        print(f"REFUSED: slot {slot} is already reopened (its latest movement "
              f"is {REOPEN_ACTION} at {mine[-1].get('ts')}). Nothing to undo."); return 2
    undoes = mine[-1]
    movement = {"slot": slot, "action": REOPEN_ACTION,
                "via": undoes.get("via"), "kind": "reopen",
                "reason": reason,
                "undoes_chain": undoes.get("chain"),
                "ts": dt.datetime.now().isoformat(timespec="seconds"),
                "ts_epoch": dt.datetime.now().timestamp()}
    if session:
        movement["session"] = session
    prev_chain = movements[-1].get("chain", "") if movements else ""
    movement["chain"] = _chain_next(prev_chain, movement)
    movements.append(movement)
    led["movements"] = movements
    led["closed_slots"] = sorted(shut_slots(movements))
    write_atomic(OUT, led, indent=1)
    print(f"slot {slot} {REOPEN_ACTION} (was {undoes.get('action')} via "
          f"{undoes.get('via')}) — compensating movement recorded; history intact")

    # Is the slot genuinely empty again, or is a person still sitting in it?
    try:
        p = subprocess.run([PY, str(ROOT / "tools" / "growth_queue.py"), "--json"],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120, cwd=str(ROOT))
        empty = {s["slot"] for s in json.loads(p.stdout).get("empty_slots", [])} \
            if p.returncode == 0 else None
    except Exception:
        empty = None
    if empty is None:
        print("NOTE: could not ask growth_queue.py whether the slot is empty. "
              "Run `python tools/queue_ledger.py seed` and check it returned.")
    elif slot in empty:
        print(f"NOTE: slot {slot} is empty on the chart, so `seed` will return "
              f"it to the work queue. Run it now.")
    else:
        print(f"WARNING: slot {slot} is NOT empty on the chart — a person still "
              f"occupies it, so `seed` will NOT return it to the work queue. "
              f"The ledger now says the slot is open while the chart says it is "
              f"filled, and that disagreement is REAL work: withdraw the person "
              f"from record/ if the closure was wrong. Reopening the ledger "
              f"alone does not undo a chart extension.")
    return 0


def show():
    led = load_ledger()
    if not led.get("generated"):
        print("queue ledger not seeded yet — run: python tools/queue_ledger.py seed")
        return 1
    print(f"queue ledger ({led['generated']}): "
          f"{len(led.get('open_slots', []))} open | "
          f"{len(led.get('closed_slots', []))} closed | "
          f"{len(led.get('movements', []))} movements | {verify_chain(led)}")
    for m in led.get("movements", [])[-10:]:
        print(f"  {m['ts']}  slot {m['slot']:>4} {m['action']:<7} via {m['via']}")
    return 0


def _selftest():
    """13 Sep, belt 5: the ledger's break-tests, made repeatable — the 11 Sep
    manual battery (bogus id refused, chain intact, tamper detected) plus the
    --since recycling guard, run against a synthetic record so the real
    ledgers are untouched."""
    import tempfile
    import shutil
    tmp = Path(tempfile.mkdtemp(prefix="ql_selftest_"))
    results = []
    global OUT, REC
    saved_out, saved_rec = OUT, REC
    try:
        (tmp / "record").mkdir()
        REC = tmp / "record"
        OUT = REC / "queue_ledger.json"
        json.dump([{"event_id": "E0900"}], open(REC / "events.json", "w"))
        json.dump([{"negative_id": "N090"}], open(REC / "negatives.json", "w"))
        json.dump([{"identity_id": "ID090"}], open(REC / "identities.json", "w"))
        # 1. bogus via refused
        rc = close("close", 501, "E9999")
        results.append(("bogus event id refused", rc == 2))
        # 2. valid close, chain stamped
        rc = close("close", 501, "E0900")
        led = json.loads(OUT.read_text(encoding="utf-8"))
        results.append(("valid close recorded", rc == 0 and
                        any(m["via"] == "E0900" for m in led["movements"])))
        results.append(("chain stamped", all(m.get("chain") for m in led["movements"])))
        # 3. verify passes clean
        results.append(("verify clean", "intact" in verify_chain(led)))
        # 4. tamper detected
        led["movements"][0]["via"] = "E0888"
        write_atomic(OUT, led, indent=1)
        results.append(("tamper detected", "CHAIN BREAK" in verify_chain(json.loads(OUT.read_text(encoding="utf-8")))))
        # restore a clean ledger, then 5. --since recycling guard
        led["movements"] = []
        write_atomic(OUT, led, indent=1)
        old = time.time() - 3600
        os.utime(REC / "events.json", (old, old))
        rc = close("close", 502, "E0900", since=time.time())
        results.append(("--since refuses ids predating session", rc == 2))
        os.utime(REC / "events.json", (time.time(), time.time()))
        rc = close("close", 502, "E0900", since=time.time() - 60)
        results.append(("--since allows fresh record", rc == 0))

        # 6. REOPEN — added 18 Sep 2026. A closure must be undoable, by a
        # compensating movement only, and the undo must survive a re-seed.
        led = json.loads(OUT.read_text(encoding="utf-8"))
        results.append(("slot is shut after close",
                        502 in shut_slots(led["movements"])))
        rc = reopen(502, "too short")
        results.append(("reopen refuses a reason that says nothing", rc == 2))
        rc = reopen(999, "slot 999 was never closed at all, so there is nothing to undo")
        results.append(("reopen refuses a slot with no movement", rc == 2))
        rc = reopen(502, "the cited event names the wrong person; closure withdrawn")
        led = json.loads(OUT.read_text(encoding="utf-8"))
        results.append(("reopen recorded", rc == 0))
        results.append(("slot is OPEN after reopen",
                        502 not in shut_slots(led["movements"])))
        results.append(("slot left closed_slots", 502 not in led["closed_slots"]))
        results.append(("history was NOT deleted — both movements survive",
                        len([m for m in led["movements"] if m["slot"] == 502]) == 2))
        results.append(("reopen names the movement it undoes",
                        any(m.get("undoes_chain") for m in led["movements"]
                            if m.get("action") == "REOPENED")))
        results.append(("chain still verifies across the reopen",
                        "intact" in verify_chain(led)))
        rc = reopen(502, "trying to reopen an already-open slot a second time")
        results.append(("reopen refuses an already-reopened slot", rc == 2))
        # re-closing a reopened slot must shut it again
        rc = close("close", 502, "E0900")
        led = json.loads(OUT.read_text(encoding="utf-8"))
        results.append(("re-closing after a reopen shuts it again",
                        rc == 0 and 502 in shut_slots(led["movements"])))
        # tamper-evidence must still bite ON a reopen movement
        led["movements"][-2]["reason"] = "forged"
        results.append(("tampering with a reopen breaks the chain",
                        "CHAIN BREAK" in verify_chain(led)))
    finally:
        OUT, REC = saved_out, saved_rec
        shutil.rmtree(tmp, ignore_errors=True)
    fails = [n for n, c in results if not c]
    for n, c in results:
        print(("PASS" if c else "FAIL"), "|", n)
    print("QUEUE LEDGER SELFTEST PASS" if not fails else f"QUEUE LEDGER SELFTEST: {len(fails)} FAILURES")
    return 1 if fails else 0


def main():
    args = sys.argv[1:]
    if not args or args[0] == "seed":
        return seed()
    if args[0] == "--selftest" or (args[0] == "selftest"):
        return _selftest()
    if args[0] == "show":
        return show()
    if args[0] == "verify":
        msg = verify_chain(load_ledger())
        print(msg)
        return 1 if "CHAIN BREAK" in msg else 0
    if args[0] == "reopen":
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("--slot", type=int, required=True)
        ap.add_argument("--reason", required=True,
                        help="why this closure was wrong, in words")
        ap.add_argument("--session", default=None)
        a = ap.parse_args(args[1:])
        return reopen(a.slot, a.reason, session=a.session)
    if args[0] in ("close", "block"):
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("--slot", type=int, required=True)
        ap.add_argument("--via", required=True)
        ap.add_argument("--session", default=None,
                        help="session id stamped into the movement")
        ap.add_argument("--since", type=float, default=None,
                        help="baseline epoch: refuse via-ids predating it")
        a = ap.parse_args(args[1:])
        return close(args[0], a.slot, a.via, session=a.session, since=a.since)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
