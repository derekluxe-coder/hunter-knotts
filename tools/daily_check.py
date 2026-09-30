#!/usr/bin/env python3
"""daily_check.py — the morning thermometer: seven machine-read numbers that
define a good project day. No adjectives. Exit 0 pass / 1 warn / 2 fail.

    python tools/daily_check.py          (the dashboard and the night runner
                                          both call this; FAIL writes the
                                          BLOCKERS file the night task obeys)
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.request

os.environ["PYTHONUTF8"] = "1"
ROOT = r"C:\Users\derek\hunter-knotts"
PY = sys.executable
BLOCKERS = os.path.join(ROOT, "scratch", "night", "BLOCKERS.txt")


def sh(cmd, timeout=180):
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return 1, f"ERR {e}"


def today():
    return time.strftime("%Y-%m-%d")


def main():
    fails, warns, lines = [], [], []

    # 1. certified readings today (queue ledger movements + engine OK runs)
    #
    # 18 Sep 2026, two fixes in one place.
    # (a) A `queue_ledger.py show` subprocess used to run here and its rc/out
    #     were discarded — both names were reassigned further down before
    #     either was read. It was dead work, and RECOVERY_STATE_TRACKER.md:814
    #     already said "Delete line 41". Deleted.
    # (b) Deleting it alone would have thrown away the one thing it printed
    #     that nothing else checks: the hash-chain verdict. Measured: neither
    #     rules_gate.py nor integrity.py mentions the chain, and the only other
    #     verify_chain caller in the project is post_session_audit.py, which is
    #     not in the session-start order. So a FORGED OR REWRITTEN LEDGER would
    #     have passed every morning check silently. It is now a FAIL, computed
    #     in-process from the ledger this function already loads.
    # (c) A REOPENED movement is the undoing of a closure and is NOT counted as
    #     movement today — otherwise retracting a slot would clear the "no slot
    #     movement today" warning that exists to notice a day with no progress.
    PROGRESS_ACTIONS = ("FILLED", "CLOSED", "CONCLUDED", "BLOCKED")
    moved = reopened = 0
    try:
        led = json.load(open(os.path.join(ROOT, "record", "queue_ledger.json"),
                             encoding="utf-8"))
        todays = [m for m in led.get("movements", [])
                  if str(m.get("ts", "")).startswith(today())]
        moved = sum(1 for m in todays if m.get("action") in PROGRESS_ACTIONS)
        reopened = sum(1 for m in todays if m.get("action") == "REOPENED")
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        from queue_ledger import verify_chain  # noqa: E402
        verdict = verify_chain(led)
        if "CHAIN BREAK" in verdict:
            fails.append("queue ledger chain: " + verdict)
    except (OSError, ValueError) as e:
        warns.append(f"queue ledger unreadable ({e}) — the definition-of-done "
                     f"ledger could not be checked at all")
    except ImportError as e:
        warns.append(f"could not import verify_chain ({e}) — the queue "
                     f"ledger's hash chain went UNCHECKED this run")
    lines.append(f"queue movement today : {moved}"
                 + (f"  (+{reopened} reopened, not counted as progress)"
                    if reopened else ""))
    if moved == 0:
        warns.append("no slot movement today (certification or a filed "
                     "NOT-ATTEMPTED is owed)")

    # 2. work ledger certified count + stranded
    certified = prepped = 0
    try:
        items = json.load(open(os.path.join(ROOT, "record", "work_ledger.json"),
                               encoding="utf-8")).get("items", [])
        certified = sum(1 for i in items if i.get("status") == "certified")
        prepped = sum(1 for i in items if i.get("status") == "prepped")
    except (OSError, ValueError):
        pass
    lines.append(f"certified of prepped : {certified} of {prepped}")

    # 3. gates clean (rules gate)
    rc, out = sh([PY, os.path.join(ROOT, "rules_gate.py")])
    lines.append(f"rules gate           : {'PASS' if rc == 0 else 'FAIL'}")
    if rc != 0:
        fails.append("rules gate failing")

    # 4. integrity warnings / breakglass standing
    bg = os.path.join(ROOT, ".claude", "BREAK_GLASS")
    bg_age = None
    if os.path.exists(bg):
        bg_age = (time.time() - os.path.getmtime(bg)) / 3600
    # 30 Sep 2026: read through tools/deploy_alarm.py - ENTRIES, not lines (a
    # git alarm spans several), a crashed retire's leftover still counts, and
    # the FAIL names the newest dated alarm and its kind instead of always
    # "printers diverged" (the one standing then was a gates refusal that had
    # deployed nothing). A raw read is the fallback, so an import problem can
    # never hide an alarm.
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import deploy_alarm
        alarm_entries = deploy_alarm.standing_entries(ROOT)
        top = deploy_alarm.newest(alarm_entries)
        top = f"[{deploy_alarm.kind(top)}] {top.splitlines()[0]}" if top else ""
    except Exception:
        alarm = os.path.join(ROOT, "scratch", "night", "DEPLOY_ALARM.txt")
        alarm_entries = []
        for f in (alarm, alarm + ".retiring"):
            if os.path.exists(f):
                alarm_entries += [l for l in open(f, encoding="utf-8",
                                                  errors="replace").read().splitlines()
                                  if l.strip()]
        top = alarm_entries[-1] if alarm_entries else ""
    lines.append(f"standing alarms      : breakglass "
                 f"{'%.1fh old' % bg_age if bg_age is not None else 'none'}, "
                 f"deploy alarms {len(alarm_entries)}")
    if alarm_entries:
        fails.append(f"{len(alarm_entries)} deploy alarm(s) standing — newest: "
                     f"{top[:150]}  (python tools/deploy_alarm.py show)")

    # 5. stranded work: uncommitted durable + unpushed + pending engine runs
    rc, out = sh(["git", "status", "--porcelain"])
    uncommitted = len([l for l in out.splitlines() if l.strip()])
    rc, out = sh(["git", "log", "origin/main..HEAD", "--oneline"])
    unpushed = len([l for l in out.splitlines() if l.strip()])
    pend = 0
    inert = 0
    eng = os.path.join(ROOT, "scratch", "vision_test", "engine")
    for d in os.listdir(eng) if os.path.isdir(eng) else []:
        if os.path.isfile(os.path.join(eng, d, "pending.json")):
            # 17 Sep 2026: A FOLDER MARKED DISCARDED/SUPERSEDED IS DEAD, AND THE
            # MARKER WAS WRITTEN FOR THIS COUNT. r0482's own note says so in
            # words: "The DISCARDED marker exists so daily_check stops counting
            # this folder as a stale pending run." It was never wired up, so the
            # warning read "10 engine run(s) pending >4h - transcripts owed"
            # when 8 were deliberately abandoned evidence ("never dispatched,
            # never answered, consumed no vote") and 1 was a re-ask whose
            # original reading is already registered. Exactly ONE was real.
            # A warning that is 90% false is a warning nobody reads, and this
            # one would have cost the next session its first twenty minutes
            # chasing inert folders - the same cost pattern as the night-owner
            # check naming the wrong file. Counted and shown, never silent.
            if any(os.path.isfile(os.path.join(eng, d, m))
                   for m in ("DISCARDED.txt", "SUPERSEDED.txt")):
                inert += 1
                continue
            if time.time() - os.path.getmtime(os.path.join(eng, d)) > 4 * 3600:
                pend += 1
    lines.append(f"stranded work        : {uncommitted} uncommitted, "
                 f"{unpushed} unpushed, {pend} stale pending runs"
                 + (f" ({inert} inert, marked discarded/superseded)" if inert else ""))
    if unpushed > 5:
        fails.append(f"{unpushed} unpushed commits — saved is not backed up")
    if pend:
        warns.append(f"{pend} engine run(s) pending >4h — transcripts owed")

    # 6. printer alignment
    rc, out = sh([PY, os.path.join(ROOT, "tools", "alignment_check.py")], 240)
    aligned = rc == 0
    lines.append(f"printers aligned     : {'YES' if aligned else 'NO'}")
    if not aligned:
        fails.append("printers misaligned (local / GitHub / live sites differ)")

    # 7. night evidence
    nlog = None
    ndir = os.path.join(ROOT, "scratch", "night")
    if os.path.isdir(ndir):
        logs = sorted((f for f in os.listdir(ndir)
                       if f.startswith("night_") and f.endswith(".log")),
                      key=lambda f: os.path.getmtime(os.path.join(ndir, f)))
        if logs:
            nlog = os.path.join(ndir, logs[-1])
    probe_ok = False
    if nlog:
        try:
            probe_ok = "permission probe OK" in open(nlog, encoding="utf-8",
                                                     errors="replace").read()
        except OSError:
            pass
    lines.append(f"night probe          : {'OK' if probe_ok else 'not on record'}")
    if nlog and time.strftime("%m-%d") in nlog and not probe_ok:
        warns.append("last night's probe did not pass — check the night log")

    print("=== DAILY CHECK —", today(), "===")
    for l in lines:
        print(" ", l)
    if warns:
        print("WARN:")
        for w in warns:
            print("  -", w)
    if fails:
        print("FAIL:")
        for f in fails:
            print("  !!", f)
        try:
            os.makedirs(os.path.dirname(BLOCKERS), exist_ok=True)
            open(BLOCKERS, "a", encoding="utf-8").write(
                f"{today()} daily_check FAIL: " + "; ".join(fails) + "\n")
        except OSError:
            pass
        return 2
    return 1 if warns else 0


if __name__ == "__main__":
    sys.exit(main())
