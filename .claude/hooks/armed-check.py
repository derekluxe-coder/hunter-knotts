#!/usr/bin/env python3
"""SessionStart hook: warn, at every session open, about armed-state that
silently drifts. Found in the 11 Sep ~01:15 adversary pass over the harness.

Checks (each prints ONE stderr line; SessionStart is advisory, never blocks):
  1. NIGHTLY JOB EXPIRY  - the local 1:03 AM task self-expires ~7 days after
     creation; nothing re-arms it and nothing reminded anyone. Warn at <48h.
  2. NIGHTLY JOB NOT FIRING - recurring daily but lastFiredAt > 26h old
     means the night shift is not running (window closed / laptop asleep).
  3. UNPUSHED COMMITS   - work committed but not on GitHub (backup gap).
  4. MODEL ROUTING      - if ~/.claude/settings.json routes to api.z.ai,
     every "independent" reader is the same GLM model: two-family consensus
     would be fake. Loud warning; routing is also stamped to session-state
     for audit. (Full refusal gate belongs in rules/, next record session.)
  5. SLEEP ON AC POWER  - laptop sleeping at night kills the 1:03 shift.

Self-test: python armed-check.py --selftest   (fixtures, no real paths touched)
"""

import glob
import json
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TASKS = os.path.join(PROJECT_ROOT, ".claude", "scheduled_tasks.json")
STATE_DIR = os.path.join(PROJECT_ROOT, ".claude", "session-state")
GLOBAL_SETTINGS = os.path.join(HOME, ".claude", "settings.json")
WARN_H, EXPIRY_H, FIRED_STALE_H = 48 * 3600, 7 * 24 * 3600, 26 * 3600


def warn(msg):
    print("[armed-check] %s" % msg, file=sys.stderr)


def check_tasks(tasks_path, now=None):
    now = now or time.time() * 1000
    try:
        tasks = json.load(open(tasks_path, encoding="utf-8"))["tasks"]
    except (OSError, ValueError, KeyError):
        return
    for t in tasks:
        created = t.get("createdAt", 0)      # ms
        last = t.get("lastFiredAt", 0)       # ms
        expires_in = created + EXPIRY_H * 1000 - now
        if 0 < expires_in < WARN_H * 1000:
            warn("nightly job '%s' expires in %.1f h - re-arm it this session "
                 "(recreate via CronCreate or the 1:03 prompt in NEXT_SESSION)"
                 % (t.get("id"), expires_in / 3.6e6))
        if t.get("recurring") and last and (now - last) > FIRED_STALE_H * 1000:
            warn("nightly job '%s' has not fired in >26 h - the night shift is "
                 "not running (window closed or laptop asleep)" % t.get("id"))


def check_unpushed(root, runner=None):
    try:
        r = subprocess.run(["git", "-C", root, "log", "--oneline",
                            "origin/main..HEAD"], capture_output=True,
                           text=True, timeout=30)
        n = len([l for l in (r.stdout or "").splitlines() if l.strip()])
        if n:
            warn("%d commit(s) not on GitHub - push this session" % n)
    except (OSError, subprocess.SubprocessError):
        pass


def check_routing(settings_path, session_id):
    try:
        env = json.load(open(settings_path, encoding="utf-8")).get("env", {})
    except (OSError, ValueError):
        return
    base = str(env.get("ANTHROPIC_BASE_URL", ""))
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        safe = re.sub(r"[^A-Za-z0-9_-]", "", session_id or "unknown")[:40]
        open(os.path.join(STATE_DIR, "routing-%s.txt" % safe), "w",
             encoding="utf-8").write("%s\n%s\n" % (time.strftime(
                 "%Y-%m-%dT%H:%M:%S"), base or "(anthropic-direct)"))
    except OSError:
        pass
    if "z.ai" in base:
        warn("MODEL ROUTING IS Z.AI - every subagent is GLM: the two reader "
             "families are NOT independent. Do NOT register two-family "
             "consensus readings this session.")


def check_sleep():
    try:
        r = subprocess.run(["powercfg", "/q", "SCHEME_CURRENT", "SUB_SLEEP",
                            "STANDBYIDLE"], capture_output=True, text=True,
                           timeout=20)
        m = re.search(r"Current AC Power Setting Index:\s*(0x[0-9a-f]+)",
                      r.stdout or "", re.IGNORECASE)
        if m and int(m.group(1), 16) > 0:
            warn("laptop SLEEPS ON AC POWER after %ss - the 1:03 AM shift "
                 "will die. Run: powercfg /change standby-timeout-ac 0"
                 % int(m.group(1), 16))
    except (OSError, subprocess.SubprocessError):
        pass


def selftest():
    import tempfile
    ok = []
    d = tempfile.mkdtemp(prefix="hk_armed_")
    tasks = os.path.join(d, "tasks.json")
    now = time.time() * 1000
    json.dump({"tasks": [{"id": "x", "recurring": True,
                          "createdAt": now - (EXPIRY_H - 3600) * 1000,
                          "lastFiredAt": now}]}, open(tasks, "w"))
    ok.append(("expiry <48h warns", _captures(lambda: check_tasks(tasks, now))))
    json.dump({"tasks": [{"id": "x", "recurring": True,
                          "createdAt": now - 10 * 24 * 3600 * 1000,
                          "lastFiredAt": now - 30 * 3600 * 1000}]},
              open(tasks, "w"))
    ok.append(("not-fired >26h warns", _captures(
        lambda: check_tasks(tasks, now))))
    json.dump({"tasks": [{"id": "x", "recurring": True, "createdAt": now,
                          "lastFiredAt": now}]}, open(tasks, "w"))
    ok.append(("healthy task silent", not _captures(
        lambda: check_tasks(tasks, now))))
    gs = os.path.join(d, "settings.json")
    json.dump({"env": {"ANTHROPIC_BASE_URL": "https://api.z.ai/api/anthropic"}},
              open(gs, "w"))
    global STATE_DIR
    STATE_DIR = d
    ok.append(("z.ai routing warns", _captures(
        lambda: check_routing(gs, "selftest"))))
    json.dump({"env": {}}, open(gs, "w"))
    ok.append(("direct routing silent", not _captures(
        lambda: check_routing(gs, "selftest2"))))
    fails = 0
    for name, passed in ok:
        fails += not passed
        print(("PASS" if passed else "FAIL"), "|", name)
    print("ALL 5 PASS" if fails == 0 else "%d FAILURES" % fails)
    return fails


def _captures(fn):
    import io
    from contextlib import redirect_stderr
    buf = io.StringIO()
    with redirect_stderr(buf):
        fn()
    return "[armed-check]" in buf.getvalue()


def main():
    if "--selftest" in sys.argv:
        return selftest()
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    sid = ""
    try:
        sid = json.loads(raw).get("session_id", "") if raw.strip() else ""
    except ValueError:
        pass
    check_tasks(TASKS)
    check_unpushed(PROJECT_ROOT)
    check_routing(GLOBAL_SETTINGS, sid)
    check_sleep()
    return 0


if __name__ == "__main__":
    sys.exit(main())
