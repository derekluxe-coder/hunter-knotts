#!/usr/bin/env python3
"""post_session_audit.py — the close-out numbers, computed, not narrated.

    python tools/post_session_audit.py [--since "2026-09-12T00:00:00"]

Appends a dated audit block to .claude/session-reports/audit_<ts>.txt and
prints it: commits since the timestamp, queue-ledger movements (with chain
verification), work-ledger rollup, tk jobs collected, pin/decay events,
BREAK_GLASS log tail, subagent lineage count. Run it before ending any
session; the corrections-gate and progress gate stay the enforcers — this is
the receipt.
"""

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / ".claude" / "session-reports"


def sh(args):
    try:
        return subprocess.run(args, cwd=str(ROOT), capture_output=True,
                              text=True, encoding="utf-8", errors="replace",
                              timeout=60).stdout.strip()
    except Exception as e:
        return f"ERR {e}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=dt.datetime.now().strftime("%Y-%m-%dT00:00:00"))
    a = ap.parse_args()

    lines = [f"POST-SESSION AUDIT — {dt.datetime.now().isoformat(timespec='seconds')}",
             f"since: {a.since}", ""]

    commits = sh(["git", "log", f"--since={a.since}",
                  "--format=%h %ad %s", "--date=iso"])
    n_commits = len([l for l in commits.splitlines() if l.strip()])
    lines.append(f"commits since baseline: {n_commits}")
    if commits:
        lines.extend("  " + l for l in commits.splitlines()[:10])

    try:
        led = json.loads((ROOT / "record" / "queue_ledger.json")
                         .read_text(encoding="utf-8"))
        sys.path.insert(0, str(ROOT / "tools"))
        import queue_ledger as ql
        moved = [m for m in led.get("movements", [])
                 if str(m.get("ts", "")) >= a.since]
        lines.append(f"queue-ledger movements: {len(moved)} "
                     f"({ql.verify_chain(led)})")
        lines.extend(f"  slot {m['slot']} {m['action']} via {m['via']}"
                     for m in moved[-8:])
    except Exception as e:
        lines.append(f"queue ledger: unreadable ({e})")

    try:
        wl = json.loads((ROOT / "record" / "work_ledger.json")
                        .read_text(encoding="utf-8")).get("items", [])
        counts = {}
        for it in wl:
            counts[it.get("status", "?")] = counts.get(it.get("status", "?"), 0) + 1
        lines.append("work ledger: " + " | ".join(f"{v} {k}"
                      for k, v in sorted(counts.items())))
    except Exception as e:
        lines.append(f"work ledger: unreadable ({e})")

    jobs = ROOT / "scratch" / "tk_jobs.jsonl"
    if jobs.exists():
        rows = [l for l in jobs.read_text(encoding="utf-8").splitlines() if l.strip()]
        collected = sum(1 for l in rows if '"collected": "2' in l or '"collected":"' in l)
        lines.append(f"tk jobs journaled: {len(rows)} (collected marker on {collected})")

    try:
        st = json.loads((ROOT / ".claude" / "session-state" / "pin_state.json")
                        .read_text(encoding="utf-8"))
        lines.append(f"pin: {st.get('pins_issued', 0)} issued, "
                     f"{st.get('decay_events', 0)} decay event(s)")
    except (OSError, ValueError):
        lines.append("pin: no state (pin_reinject has not run)")

    bg = ROOT / ".claude" / "session-state" / "breakglass_log.jsonl"
    if bg.exists():
        tail = bg.read_text(encoding="utf-8").splitlines()[-3:]
        lines.append(f"BREAK_GLASS log: {len(bg.read_text(encoding='utf-8').splitlines())} entries")
        lines.extend("  " + l[:120] for l in tail)

    sub = ROOT / "scratch" / "subagent_log.jsonl"
    if sub.exists():
        lines.append(f"subagent lineage: {len(sub.read_text(encoding='utf-8').splitlines())} entries")

    status = sh(["git", "status", "--porcelain"])
    lines.append(f"uncommitted now: {len([l for l in status.splitlines() if l.strip()])} files")

    REPORTS.mkdir(parents=True, exist_ok=True)
    out = REPORTS / f"audit_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\n[audit written to {out.relative_to(ROOT)}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
