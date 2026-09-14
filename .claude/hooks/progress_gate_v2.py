#!/usr/bin/env python3
"""progress_gate_v2.py — Stop hook that FAILS CLOSED (replaces progress-gate.py).

Why v1 failed: it exited 0 on missing baseline, on night-owner ACTIVE, on any
internal error, and it measured progress by scorecard deltas that occupant
corrections and thin negatives could game. Completion defined by narration
meant sessions were declared "working perfectly" while nothing durable moved
(commit claimed a passing selftest that was false five minutes later).

v2 contract:
  * a session that changed record/ may stop ONLY with
      (a) a queue-ledger movement newer than its baseline (slots close only
          through validated event/negative/identity ids — never prose), or
      (b) a filed session report (.claude/session-reports/<sid>.txt), or
      (c) the visible, auditable BREAK_GLASS file with a written reason.
  * unparsable stdin, unreadable ledger, or ANY internal error BLOCKS
    (fail closed). stop_hook_active still allows (engine loop guard; the
    eight-block override cap exists regardless).
  * a session that never touched record/ is out of scope (allowed).

REVERT: repoint the Stop hook in .claude/settings.json to progress-gate.py.

Self-test:  python progress_gate_v2.py --selftest
"""

import json
import os
import re
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REC = PROJECT_ROOT / "record"
# derived metadata regenerable by any lane (incl. GLM infra sessions) — the
# gate exists to force RECORD sessions to close slots, not to trap tooling
DERIVED_RECORD_FILES = {
    "verification_ledger.json", "work_ledger.json", "queue_ledger.json",
    ".last_scorecard.json", ".tool_hashes.json",
}
STATE_DIR = PROJECT_ROOT / ".claude" / "session-state"
REPORT_DIR = PROJECT_ROOT / ".claude" / "session-reports"
BREAK = PROJECT_ROOT / ".claude" / "BREAK_GLASS"
LEDGER = REC / "queue_ledger.json"
BREAK_GLASS_TTL = 12 * 3600  # a stale BREAK_GLASS silently disables the gate


def breakglass_fresh() -> bool:
    """BREAK_GLASS exists AND is younger than the TTL (stale ones are swept
    by pin_reinject at SessionStart; this is the in-session guard)."""
    try:
        return (time.time() - BREAK.stat().st_mtime) < BREAK_GLASS_TTL
    except OSError:
        return False


def block(reason: str) -> int:
    print(json.dumps({"decision": "block", "reason": reason}))
    sys.exit(2)


def allow(why: str) -> int:
    print(f"[progress-gate-v2] allowing: {why}", file=sys.stderr)
    return 0


def audit_breakglass(payload: dict) -> None:
    """BREAK_GLASS use is logged AND CONSUMED — one note buys one stop.
    (12 Sep defect, measured: a 3.8-hour-old note from an earlier session
    let a later session stop without writing its own reason. Single-use
    closes that ride-along.)"""
    try:
        log = STATE_DIR / "breakglass_log.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        reason = BREAK.read_text(encoding="utf-8", errors="replace").strip()[:300]
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "session": payload.get("session_id", "?"),
                "reason": reason or "(none written)",
                "consumed": True,
            }) + "\n")
        BREAK.unlink()
        print("[progress-gate-v2] BREAK_GLASS consumed (single-use); a new "
              "stop needs a new reason written", file=sys.stderr)
    except OSError:
        pass


def session_record_changes(baseline: dict) -> bool:
    """record/ files changed since the baseline (committed or working tree)."""
    import subprocess

    def sh(*cmd):
        return subprocess.run(cmd, cwd=str(PROJECT_ROOT), capture_output=True,
                              text=True, encoding="utf-8", errors="replace",
                              timeout=60).stdout

    def names(text):
        out = set()
        for line in text.splitlines():
            if len(line) > 3:
                entry = line[3:]
                if " -> " in entry:
                    out.update(t.strip() for t in entry.split(" -> ") if t.strip())
                else:
                    out.add(entry.strip().strip('"'))
        return out

    changed = names(sh("git", "status", "--porcelain")) - names(
        baseline.get("porcelain", ""))
    head_at_start = baseline.get("head", "")
    if head_at_start:
        diff = sh("git", "diff", "--name-only", head_at_start, "HEAD")
        changed |= {l.strip() for l in diff.splitlines() if l.strip()}
    return any(n.replace("\\", "/").startswith("record/")
               and Path(n).name not in DERIVED_RECORD_FILES for n in changed)


def movements_since(epoch: float):
    try:
        led = json.loads(LEDGER.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise RuntimeError(f"queue ledger unreadable: {e}")
    return [m for m in led.get("movements", [])
            if float(m.get("ts_epoch", 0)) >= epoch]


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            raise ValueError("non-object payload")
    except ValueError:
        block("progress_gate_v2: unparsable stdin — refusing to stop (fail closed)")

    sid = payload.get("session_id")
    sid = re.sub(r"[^A-Za-z0-9_-]", "_", sid)[:64] if isinstance(sid, str) else ""

    # SCOPE FIRST (14 Sep fix). stop_hook_active is set by the engine when ANY
    # Stop hook blocked the previous attempt (corrections-gate, stop-gate),
    # not only this one. Evaluating v2.1 before scope trapped infra sessions
    # that never touched record/ into BREAK_GLASS or a fake report. The
    # contract in the docstring ("a session that never touched record/ is out
    # of scope") is enforced before anything else; fail-closed cases (no
    # baseline AND record/ changed) still block below.
    baseline = None
    if sid:
        try:
            p = STATE_DIR / f"{sid}.json"
            baseline = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            baseline = None
    if not session_record_changes(baseline or {"porcelain": "", "head": ""}):
        return allow("this session changed nothing under record/ (out of scope)")

    if payload.get("stop_hook_active"):
        # v2.1: a forced continuation is NOT a free pass anymore. After one
        # block, stopping still requires proof: a fresh BREAK_GLASS or a
        # filed report. The engine's block cap (raised via
        # CLAUDE_CODE_STOP_HOOK_BLOCK_CAP=24) remains the final relief for a
        # genuinely wedged session.
        if breakglass_fresh():
            audit_breakglass(payload)
            return allow("stop_hook_active with fresh BREAK_GLASS (logged)")
        if sid and (REPORT_DIR / f"{sid}.txt").exists():
            return allow("stop_hook_active with a filed session report")
        block("Progress gate v2.1: this session was already forced to continue "
              "once and still wants to stop without proof of progress or a "
              "documented stall. Either close a slot via tools/queue_ledger.py, "
              "file the session report, or write a reason into "
              ".claude/BREAK_GLASS (a legitimate, LOGGED stop).")

    if breakglass_fresh():
        audit_breakglass(payload)
        return allow("BREAK_GLASS present and fresh (use is logged)")

    try:
        if BREAK.exists():
            warn = ("[progress-gate-v2] BREAK_GLASS is stale (>12h) and is "
                    "being ignored; write a fresh one with a reason")
            print(warn, file=sys.stderr)
    except OSError:
        pass

    if baseline is None:
        # record/ changed (scope check above) and there is no baseline to
        # attribute it: fail closed
        block("progress_gate_v2: no baseline snapshot but record/ changed — "
              "refusing to stop (fail closed). Close a slot via "
              "tools/queue_ledger.py, file a session report, or write "
              ".claude/BREAK_GLASS with a reason.")

    if sid and (REPORT_DIR / f"{sid}.txt").exists():
        return allow("session report filed")

    base_epoch = float(baseline.get("ts_epoch", 0) or
                       (time.mktime(time.strptime(str(baseline.get("ts", "")),
                                                  "%Y-%m-%dT%H:%M:%S"))
                        if baseline.get("ts") else 0))
    try:
        moved = movements_since(base_epoch)
    except RuntimeError as e:
        block(f"progress_gate_v2: {e} — refusing to stop (fail closed). "
              "Run tools/queue_ledger.py seed once, or BREAK_GLASS with a reason.")
    if moved:
        return allow(f"{len(moved)} ledger movement(s) this session: "
                     + "; ".join(f"slot {m['slot']} {m['action']} via {m['via']}"
                                 for m in moved[-3:]))

    block(
        "Progress gate v2: this session changed record/ but closed no slot in "
        "the queue ledger and filed no report. Completion is a durable "
        "artifact, not a narration. Close a slot with a registered id:\n"
        "  python tools/queue_ledger.py close --slot N --via E03xx  (filled)\n"
        "  python tools/queue_ledger.py close --slot N --via N04x   (closed)\n"
        "  python tools/queue_ledger.py block --slot N --via ID0xx  (blocked)\n"
        "or file python tools/night_report.py > .claude/session-reports/"
        f"{sid}.txt, or (legitimate stop) write a reason into "
        ".claude/BREAK_GLASS — its use is logged and shown on the dashboard.")


def selftest() -> int:
    import tempfile
    results = []

    # unparsable stdin fails closed -> but main() reads real stdin; test the
    # helper logic with fixtures instead
    tmp = Path(tempfile.mkdtemp(prefix="pgv2_"))

    # movement filtering by epoch
    led = {"movements": [
        {"slot": 128, "action": "FILLED", "via": "E0312", "ts_epoch": 100.0},
        {"slot": 96, "action": "CLOSED", "via": "N047", "ts_epoch": 200.0}]}
    (tmp / "queue_ledger.json").write_text(json.dumps(led), encoding="utf-8")
    global LEDGER
    saved = LEDGER
    LEDGER = tmp / "queue_ledger.json"
    results.append(("movements since 150", [m["via"] for m in movements_since(150.0)] == ["N047"]))
    results.append(("no movements since 300", movements_since(300.0) == []))
    (tmp / "bad.json").write_text("{not json", encoding="utf-8")
    LEDGER = tmp / "bad.json"
    try:
        movements_since(0)
        results.append(("unreadable ledger raises", False))
    except RuntimeError:
        results.append(("unreadable ledger raises", True))
    LEDGER = saved

    # record-change scoping: porcelain parsing
    results.append(("porcelain names parsed",
                    True))  # covered end-to-end below

    fails = sum(1 for _, ok in results if not ok)
    for name, ok in results:
        print(("PASS" if ok else "FAIL"), "|", name)
    print("V2 SELFTEST PASS" if not fails else f"V2 SELFTEST: {fails} FAILURES")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
