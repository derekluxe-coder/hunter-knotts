#!/usr/bin/env python3
"""Retire standing deploy alarms once a later round proves them resolved.

scratch/night/DEPLOY_ALARM.txt is appended by publish.py (HALF-DEPLOY) and by
tools/close_print.py (any failed close print). Until 30 Sep 2026 NOTHING ever
removed a line from it, although publish.py's own HALF-DEPLOY text says "This
line stays until both sides verify". So a gates-REFUSED close print on 26 Sep,
which deployed nothing at all, stood as a daily_check FAIL ("printers diverged
and never reconciled") after the 27 Sep deploy had live-verified both sites and
alignment_check.py read ALIGNED. A FAIL that is always on teaches every session
to read past FAIL lines, which is worse than no check.

The one event that proves every earlier alarm resolved is publish.py reaching
DEPLOYED AND LIVE VERIFIED: the current build is on both sites and verified.
ALIGNED alone does NOT prove it - alignment_check.py compares deploy/ with the
live sites and checks git is clean, but never checks that deploy/ was rebuilt
from record/ - so the manual path below requires ALIGNED *and* a published
RESUME computed on a later day than every alarm line.

Retiring MOVES lines to scratch/night/DEPLOY_ALARM.resolved.log together with
the evidence; nothing is deleted. The resolved log is written BEFORE the alarm
file is touched, so a crash in between leaves the alarm standing (fail-safe:
at worst a line is logged twice, never lost). A line appended while a retire
is running is kept standing.

  publish.py calls retire() itself after DEPLOYED AND LIVE VERIFIED.
  python tools/deploy_alarm.py show
  python tools/deploy_alarm.py retire --evidence "what proves it resolved"
      (REFUSES unless alignment_check.py reads ALIGNED now AND the published
       RESUME was computed on a day strictly after the newest alarm line)
  python tools/deploy_alarm.py --selftest
"""

import datetime as dt
import os
import re
import subprocess
import sys

os.environ["PYTHONUTF8"] = "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def paths(root=ROOT):
    night = os.path.join(root, "scratch", "night")
    return (os.path.join(night, "DEPLOY_ALARM.txt"),
            os.path.join(night, "DEPLOY_ALARM.resolved.log"))


def _read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        return f.read()


def standing(root=ROOT):
    return [l for l in _read(paths(root)[0]).splitlines() if l.strip()]


def retire(evidence, root=ROOT, now=None):
    """Move every standing alarm line to the resolved log. Returns the count."""
    alarm, resolved = paths(root)
    before = _read(alarm)
    lines = [l for l in before.splitlines() if l.strip()]
    if not lines:
        return 0
    stamp = (now or dt.datetime.now()).isoformat(timespec="seconds")
    with open(resolved, "a", encoding="utf-8") as f:
        f.write(f"{stamp} RETIRED {len(lines)} line(s). Evidence: {evidence}\n")
        for l in lines:
            f.write(f"    {l}\n")
    after = _read(alarm)
    rest = after[len(before):] if after.startswith(before) else after
    if rest.strip():
        tmp = alarm + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="") as f:
            f.write(rest)
        os.replace(tmp, alarm)
    else:
        os.remove(alarm)
    return len(lines)


def _line_date(line):
    m = re.match(r"\s*(\d{4}-\d{2}-\d{2})", line)
    return dt.date.fromisoformat(m.group(1)) if m else None


def _resume_computed(root=ROOT):
    text = _read(os.path.join(root, "deploy", "main", "record", "RESUME.md"))
    m = re.search(r"Computed\s+(\d{4}-\d{2}-\d{2})", text)
    return dt.date.fromisoformat(m.group(1)) if m else None


def _alignment(root=ROOT):
    p = subprocess.run([sys.executable, os.path.join(root, "tools", "alignment_check.py")],
                       cwd=root, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=300)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def manual_retire(evidence, root=ROOT, align=_alignment, now=None):
    """Returns (count, message). count is None when refused."""
    lines = standing(root)
    if not lines:
        return 0, "no standing deploy alarm"
    if len((evidence or "").strip()) < 20:
        return None, "REFUSED: --evidence must say what proves the alarm resolved"
    dates = [_line_date(l) for l in lines]
    if None in dates:
        return None, ("REFUSED: an alarm line has no leading date, so no later "
                      "deploy can be shown to post-date it; resolve it by hand")
    computed = _resume_computed(root)
    if computed is None:
        return None, "REFUSED: deploy/main/record/RESUME.md carries no Computed date"
    if computed <= max(dates):
        return None, (f"REFUSED: the published RESUME was computed {computed}, not "
                      f"after the newest alarm ({max(dates)}); only a later "
                      "live-verified deploy resolves it")
    rc, out = align(root)
    if rc != 0 or "ALIGNED" not in out or "MISALIGNED" in out:
        return None, "REFUSED: alignment_check.py does not read ALIGNED now:\n" + out[-800:]
    n = retire(f"{evidence.strip()} | checked: alignment_check ALIGNED; published "
               f"RESUME computed {computed}, after the newest alarm {max(dates)}",
               root=root, now=now)
    return n, f"retired {n} line(s) -> {paths(root)[1]}"


def _selftest():
    import tempfile
    fails = []

    def check(cond, what):
        print(("  ok    " if cond else "  FAIL  ") + what)
        if not cond:
            fails.append(what)

    def make(root, alarm_text=None, computed=None):
        os.makedirs(os.path.join(root, "scratch", "night"), exist_ok=True)
        os.makedirs(os.path.join(root, "deploy", "main", "record"), exist_ok=True)
        a = paths(root)[0]
        if alarm_text is None:
            if os.path.exists(a):
                os.remove(a)
        else:
            open(a, "w", encoding="utf-8").write(alarm_text)
        if computed:
            open(os.path.join(root, "deploy", "main", "record", "RESUME.md"), "w",
                 encoding="utf-8").write(f"head\nComputed {computed} by publish.py.\n")

    aligned = lambda root: (0, "ALIGNED — local == GitHub == both live sites")
    misaligned = lambda root: (1, "MISALIGNED:\n  !! main LIVE STALE")
    two = ("2026-09-26T06:46:52 CLOSE PRINT FAILED at step 1\n\n"
           "2026-09-26T07:00:00 HALF-DEPLOY: main deployed, the other FAILED\n")
    ev = "publish.py --deploy: both sites deployed and live-verified"

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved = paths(root)
        make(root)
        check(retire(ev, root) == 0 and not os.path.exists(resolved),
              "no alarm file: retires nothing and writes no log")
        make(root, "\n  \n")
        check(retire(ev, root) == 0, "blank-only alarm file: retires nothing")
        make(root, two)
        n = retire(ev, root)
        log = _read(resolved)
        check(n == 2, "two standing lines (and a blank) are retired as two")
        check(not os.path.exists(alarm), "the alarm file is gone after a full retire")
        check("RETIRED 2 line(s)" in log and ev in log and "CLOSE PRINT FAILED" in log
              and "HALF-DEPLOY" in log, "the resolved log holds the evidence and both lines")
        check(retire(ev, root) == 0 and _read(resolved) == log,
              "a second retire is a no-op and leaves the log unchanged")

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved = paths(root)
        make(root, two)
        real_read = _read
        state = {"calls": 0}

        def racing_read(path, _real=real_read):
            text = _real(path)
            if path == alarm:
                state["calls"] += 1
                if state["calls"] == 2:  # a writer appends mid-retire
                    return text + "2026-09-30T09:00:00 HALF-DEPLOY: late line\n"
            return text
        globals()["_read"] = racing_read
        try:
            retire(ev, root)
        finally:
            globals()["_read"] = real_read
        check(standing(root) == ["2026-09-30T09:00:00 HALF-DEPLOY: late line"],
              "a line appended during a retire stays standing")

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved = paths(root)
        make(root, two)
        real_remove = os.remove

        def boom(p):
            raise OSError("simulated crash before removal")
        os.remove = boom
        try:
            try:
                retire(ev, root)
                crashed = False
            except OSError:
                crashed = True
        finally:
            os.remove = real_remove
        check(crashed and len(standing(root)) == 2 and "RETIRED 2" in _read(resolved),
              "a crash after logging leaves the alarm STANDING (fail-safe)")

    with tempfile.TemporaryDirectory() as root:
        make(root, two, computed="2026-09-26")
        n, msg = manual_retire(ev, root, align=aligned)
        check(n is None and "not after" in msg and len(standing(root)) == 2,
              "manual: RESUME computed the SAME day as the alarm is refused")
        make(root, two, computed="2026-09-25")
        n, msg = manual_retire(ev, root, align=aligned)
        check(n is None and len(standing(root)) == 2,
              "manual: RESUME computed BEFORE the alarm is refused")
        make(root, two, computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=misaligned)
        check(n is None and "ALIGNED" in msg and len(standing(root)) == 2,
              "manual: a later RESUME but MISALIGNED sites is refused")
        n, msg = manual_retire("short", root, align=aligned)
        check(n is None and "evidence" in msg and len(standing(root)) == 2,
              "manual: missing or thin evidence is refused")
        make(root, "CLOSE PRINT FAILED, no date on this line\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned)
        check(n is None and "no leading date" in msg and len(standing(root)) == 1,
              "manual: an undated alarm line is refused")
        make(root, two, computed="2026-09-27")
        os.remove(os.path.join(root, "deploy", "main", "record", "RESUME.md"))
        n, msg = manual_retire(ev, root, align=aligned)
        check(n is None and len(standing(root)) == 2,
              "manual: no published RESUME is refused")
        make(root, two, computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned)
        check(n == 2 and standing(root) == [] and "alignment_check ALIGNED" in _read(paths(root)[1]),
              "manual: later RESUME + ALIGNED retires, and the log records both checks")

    print(f"\n{'SELFTEST FAILED: ' + str(len(fails)) if fails else 'SELFTEST PASSED'}")
    return 1 if fails else 0


def main(argv):
    if "--selftest" in argv:
        return _selftest()
    if not argv or argv[0] == "show":
        lines = standing()
        print(f"{len(lines)} standing deploy alarm line(s)")
        for l in lines:
            print("  " + l)
        return 0
    if argv[0] == "retire":
        if "--evidence" not in argv or argv.index("--evidence") + 1 >= len(argv):
            print("usage: deploy_alarm.py retire --evidence \"what proves it resolved\"")
            return 2
        n, msg = manual_retire(argv[argv.index("--evidence") + 1])
        print(msg)
        return 1 if n is None else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
