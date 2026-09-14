#!/usr/bin/env python3
"""pin_reinject.py — constraint pinning against Governance Decay.

The verified failure mode (arXiv 2606.22528): constraints carried only in
conversation are silently dropped by compaction; post-compaction violation
rates run 30-59%, and constraints that survive the summary produce 0%. The
docs-verified fix: CLAUDE.md is re-read from disk verbatim after every
compaction, and a SessionStart hook with matcher "compact" re-injects a
pinned block as fresh context — the official recipe.

This hook serves BOTH re-injection points:
  * SessionStart (matcher "compact" — also fires for startup/clear/resume,
    where a pin is harmless and useful): print PIN.md to stdout (plain text
    stdout is added to context). Also CONSUMES any BREAK_GLASS (logged;
    one note buys one stop) and logs a stale one (>12h) as expired.
  * UserPromptSubmit: if the last pin is older than REPIN_EVERY_SEC, re-inject
    (belt and suspenders for missed compaction events); otherwise silent.

Decay events (pins issued after the first) are counted in
.claude/session-state/pin_state.json — the dashboard shows the count.

Self-test:  python pin_reinject.py --selftest
"""

import json
import os
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
PIN = PROJECT_ROOT / ".claude" / "PIN.md"
STATE = PROJECT_ROOT / ".claude" / "session-state" / "pin_state.json"
BREAK = PROJECT_ROOT / ".claude" / "BREAK_GLASS"
REPIN_EVERY_SEC = 30 * 60
BREAK_GLASS_TTL = 12 * 3600


def read_state():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write_state(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st), encoding="utf-8")
    os.replace(tmp, STATE)


def sweep_stale_breakglass():
    """CONSUME any BREAK_GLASS at SessionStart/UserPromptSubmit (14 Sep): a
    new prompt or session proves the stop the note granted has happened, so
    one note buys exactly one stop. progress_gate_v2 only LOGS the use at
    Stop; consuming it there let a sibling hook's veto burn the note before
    the retry. A note older than the TTL is debris and is logged as such."""
    try:
        if not BREAK.exists():
            return
        age = time.time() - BREAK.stat().st_mtime
        reason = BREAK.read_text(encoding="utf-8", errors="replace").strip()[:200]
        BREAK.unlink()
        log = STATE.parent / "breakglass_log.jsonl"
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "event": "EXPIRED-AND-REMOVED" if age > BREAK_GLASS_TTL else "CONSUMED",
                "age_h": round(age / 3600, 1),
                "reason": reason}) + "\n")
        print(f"[pin] BREAK_GLASS {'expired' if age > BREAK_GLASS_TTL else 'consumed'} "
              f"({age/3600:.1f}h old) and removed", file=sys.stderr)
    except OSError:
        pass


def issue_pin(st, why):
    pin_text = PIN.read_text(encoding="utf-8").strip()
    st["last_pin"] = time.time()
    st["pins_issued"] = st.get("pins_issued", 0) + 1
    if st["pins_issued"] > 1:
        st["decay_events"] = st.get("decay_events", 0) + 1
        print(f"[pin] decay event #{st['decay_events']} ({why}) — re-injecting",
              file=sys.stderr)
    write_state(st)
    # plain-text stdout from SessionStart/UserPromptSubmit is added to context
    print(f"[CONSTRAINT PIN — {why} — these rules outrank any conversation "
          f"summary]\n{pin_text}")


def handle(payload: dict) -> int:
    source = payload.get("hook_event_name") or os.environ.get("CLAUDE_HOOK_EVENT", "")
    st = read_state()

    if source == "SessionStart":
        sweep_stale_breakglass()
        matcher = str(payload.get("matcher") or payload.get("source") or "")
        why = f"session start ({matcher})" if matcher else "session start"
        issue_pin(st, why)
        return 0

    if source == "UserPromptSubmit":
        sweep_stale_breakglass()
        if time.time() - float(st.get("last_pin", 0)) > REPIN_EVERY_SEC:
            issue_pin(st, "periodic re-pin")
        return 0

    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            return 0
    except ValueError:
        return 0  # advisory hook: never block on garbage
    return handle(payload)


def selftest() -> int:
    import tempfile
    global STATE, PIN, BREAK
    tmpdir = Path(tempfile.mkdtemp(prefix="pin_selftest_"))
    PIN = tmpdir / "PIN.md"
    PIN.write_text("PIN SELFTEST CONTENT", encoding="utf-8")
    STATE = tmpdir / "pin_state.json"
    results = []

    # SessionStart (compact matcher) prints the pin
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        main_wrapped({"hook_event_name": "SessionStart", "matcher": "compact"})
    out = buf.getvalue()
    results.append(("compact start prints pin", "PIN SELFTEST CONTENT" in out))

    # an AGED pin triggers re-issue on the next prompt, counted as decay
    st = read_state()
    st["last_pin"] = time.time() - 3600  # force past the window
    write_state(st)
    buf = io.StringIO()
    with redirect_stdout(buf):
        main_wrapped({"hook_event_name": "UserPromptSubmit"})
    st = read_state()
    results.append(("aged pin re-issued as decay", st.get("decay_events") == 1
                    and "PIN SELFTEST CONTENT" in buf.getvalue()))

    # fresh pin suppresses immediate re-pin
    buf = io.StringIO()
    with redirect_stdout(buf):
        main_wrapped({"hook_event_name": "UserPromptSubmit"})
    results.append(("within window stays silent", buf.getvalue() == ""))

    # stale BREAK_GLASS removed, fresh one kept
    BREAK = tmpdir / "BREAK_GLASS"
    BREAK.write_text("test reason", encoding="utf-8")
    import os as _os
    old = time.time() - 13 * 3600
    _os.utime(BREAK, (old, old))
    buf = io.StringIO()
    with redirect_stdout(buf):
        main_wrapped({"hook_event_name": "SessionStart", "matcher": "compact"})
    results.append(("stale breakglass removed", not BREAK.exists()))
    BREAK.write_text("fresh reason", encoding="utf-8")
    main_wrapped({"hook_event_name": "SessionStart", "matcher": "compact"})
    results.append(("fresh breakglass consumed (one note, one stop)", not BREAK.exists()))
    logp = STATE.parent / "breakglass_log.jsonl"
    results.append(("consumption logged",
                    logp.exists() and '"CONSUMED"' in logp.read_text(encoding="utf-8")))

    fails = sum(1 for _, ok in results if not ok)
    for name, ok in results:
        print(("PASS" if ok else "FAIL"), "|", name)
    print("PIN SELFTEST PASS" if not fails else f"PIN SELFTEST: {fails} FAILURES")
    return 1 if fails else 0


def main_wrapped(payload):
    """Run handle() against a synthetic payload without touching real stdin."""
    handle(payload)


if __name__ == "__main__":
    sys.exit(main())
