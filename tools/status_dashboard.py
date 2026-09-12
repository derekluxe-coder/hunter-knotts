#!/usr/bin/env python3
"""status_dashboard.py — one screen answers: is it alive? did it ship? is it safe?

    python tools/status_dashboard.py

Lines: routing / uncommitted / last commit+push / scorecard / work ledger /
TK jobs / night task / live sessions / break glass / debts. Everything is
computed from disk, nothing narrated. Exit 0 always (it is a dashboard).
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(r"C:\Users\derek\hunter-knotts")
HOME = Path.home()
SETTINGS = HOME / ".claude" / "settings.json"


def sh(args, cwd=None):
    try:
        p = subprocess.run(args, cwd=cwd or str(ROOT), capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=60)
        return p.stdout.strip()
    except Exception as e:
        return f"ERR {e}"


def routing_line():
    env_url = os.environ.get("ANTHROPIC_BASE_URL", "")
    try:
        file_url = str(json.loads(SETTINGS.read_text(encoding="utf-8"))
                       .get("env", {}).get("ANTHROPIC_BASE_URL", ""))
    except (OSError, ValueError):
        file_url = "(unreadable)"
    zai = "z.ai" in env_url or "z.ai" in file_url
    tag = "  *** Z.AI — FAKE INDEPENDENCE: NO RECORD WORK ***" if zai else ""
    return (f"env {env_url or '(anthropic-direct)'} | "
            f"file {file_url or '(anthropic-direct)'}{tag}")


def ledger_line():
    p = ROOT / "record" / "work_ledger.json"
    if not p.exists():
        return "work ledger MISSING (run tools/build_work_ledger.py)"
    try:
        items = json.loads(p.read_text(encoding="utf-8")).get("items", [])
    except ValueError:
        return "work ledger UNPARSEABLE"
    counts = {}
    for it in items:
        counts[it.get("status", "?")] = counts.get(it.get("status", "?"), 0) + 1
    old = sum(1 for it in items
              if it.get("status") in ("prepped", "certified")
              and time.time() - it.get("created_ts", time.time()) > 86400)
    base = " | ".join(f"{v} {k}" for k, v in sorted(counts.items()))
    warn = f"  WARNING: {old} prepped/certified unapplied >24h" if old else ""
    return f"{len(items)} items [{base}]{warn}"


def night_line():
    try:
        p = subprocess.run(["schtasks", "/query", "/tn", "HK-Night", "/fo", "LIST",
                            "/v"], capture_output=True, text=True, timeout=30)
        out = p.stdout or ""
        if p.returncode != 0 or "ERROR" in out:
            # fall back to the in-app cron (fires only while a window is open)
            try:
                tasks = json.loads((ROOT / ".claude" / "scheduled_tasks.json")
                                   .read_text(encoding="utf-8"))["tasks"]
                t = tasks[0]
                age_h = (time.time() * 1000 - t.get("lastFiredAt", 0)) / 3.6e6
                return (f"NO Windows task; in-app cron {t.get('id')} "
                        f"(open-window only), last fired {age_h:.0f}h ago")
            except Exception:
                return "NO scheduler at all"
        nxt = [l.split(":", 1)[1].strip() for l in out.splitlines()
               if l.strip().startswith(("Next Run Time", "Scheduled Task State"))]
        return "; ".join(nxt) if nxt else out.splitlines()[0]
    except Exception as e:
        return f"ERR {e}"


def live_sessions():
    n = 0
    projects = HOME / ".claude" / "projects"
    if projects.exists():
        cutoff = time.time() - 900
        for jf in projects.rglob("*.jsonl"):
            try:
                if jf.stat().st_mtime > cutoff:
                    n += 1
            except OSError:
                pass
    return f"{n} transcript(s) modified in the last 15 min"


def main() -> int:
    print("=== HUNTER-KNOTTS STATUS ===")
    print("routing     :", routing_line())
    uncommitted = sh(["git", "status", "--porcelain"])
    n_unc = len([l for l in uncommitted.splitlines() if l.strip()])
    print("uncommitted :", n_unc, "files")
    print("last commit :", sh(["git", "log", "-1", "--format=%h %cr — %s"]))
    unpushed = sh(["git", "log", "origin/main..HEAD", "--oneline"])
    print("unpushed    :", len([l for l in unpushed.splitlines() if l.strip()]), "commit(s)")
    sc = ROOT / "record" / ".last_scorecard.json"
    try:
        print("scorecard   :", sc.read_text(encoding="utf-8").strip())
    except OSError:
        print("scorecard   : MISSING (no publish has run)")
    print("work ledger :", ledger_line())
    jobs = ROOT / "scratch" / "tk_jobs.jsonl"
    print("tk jobs     :", sum(1 for l in jobs.read_text(encoding="utf-8")
                               .splitlines() if l.strip()) if jobs.exists() else "none logged")
    print("night task  :", night_line())
    print("sessions    :", live_sessions())
    bg = ROOT / ".claude" / "BREAK_GLASS"
    if bg.exists():
        try:
            age_h = (time.time() - bg.stat().st_mtime) / 3600
            print(f"break glass : SET ({age_h:.1f}h old"
                  + (" — EXPIRED, gate ignores it" if age_h > 12 else "") + ")")
        except OSError:
            print("break glass : SET")
    else:
        print("break glass : not set")
    try:
        st = json.loads((ROOT / ".claude" / "session-state" / "pin_state.json")
                        .read_text(encoding="utf-8"))
        print(f"pin         : {st.get('pins_issued', 0)} issued, "
              f"{st.get('decay_events', 0)} decay event(s), "
              f"last {time.strftime('%H:%M', time.localtime(st.get('last_pin', 0)))}")
    except (OSError, ValueError):
        print("pin         : no state yet (pin_reinject has not fired)")
    sub = ROOT / "scratch" / "subagent_log.jsonl"
    if sub.exists():
        n = len(sub.read_text(encoding="utf-8").splitlines())
        print(f"subagents   : {n} lineage entries")
    debts = ROOT / "scratch" / "INFRASTRUCTURE_DEBTS.md"
    open_debts = 0
    if debts.exists():
        open_debts = sum(1 for l in debts.read_text(encoding="utf-8")
                         .splitlines() if l.startswith("## ") and "OPEN" in l)
    print("infra debts :", open_debts, "open (scratch/INFRASTRUCTURE_DEBTS.md)")
    print("chart note  : persons-on-site and empty-parent-slots are DIFFERENT numbers — never compare them")
    return 0


if __name__ == "__main__":
    sys.exit(main())
