#!/usr/bin/env python3
"""close_print.py — the one-command closing print: session ends, everything
prints, all three printers agree or a loud alarm names the one that doesn't.

    python tools/close_print.py [--skip-deploy]

Sequence (each step must pass before the next):
  1. gates+build   publish.py (dry)        -> READY or STOP
  2. commit+push   record/, deploy/, tools/, root scripts, CLAUDE.md,
                   NEXT_SESSION.md — explicit paths, never -A
  3. deploy+verify publish.py --deploy --verify-live (skipped with --skip-deploy)
  4. alignment     tools/alignment_check.py -> local == GitHub == live sites

Result line (also appended to scratch/night/close_print.log):
    CLOSE PRINT OK — all printers aligned at <commit>
or  CLOSE PRINT FAILED at step N — <reason>   (alarm also written to
    scratch/night/DEPLOY_ALARM.txt, which the dashboard carries)
"""

import datetime as dt
import os
import subprocess
import sys
import time

os.environ["PYTHONUTF8"] = "1"
ROOT = r"C:\Users\derek\hunter-knotts"
PY = sys.executable
LOG = os.path.join(ROOT, "scratch", "night", "close_print.log")
ALARM = os.path.join(ROOT, "scratch", "night", "DEPLOY_ALARM.txt")


# Step 2 commits exactly these (explicit paths, never -A). Module level so
# tools/deploy_alarm.py can check the same list before retiring a commit alarm.
COMMIT_PATHS = ["record", "deploy", "tools", "CLAUDE.md", "NEXT_SESSION.md",
                "build.py", "publish.py", "generate.py", "netlify.py",
                "verify.py", "verify_all.py", "integrity.py", "crop.py",
                "rules_gate.py", "arith.py", "sweep.py", "tworead.py",
                "no_guess_audit.py", "rules"]


def sh(cmd, cwd=ROOT, timeout=1800):
    # 30 Sep 2026: a timeout used to raise straight out of main(), past every
    # step's alarm() - a deploy killed at 30 min left NO standing alarm. It now
    # returns rc 124, so the step's own alarm path fires. The WHOLE process
    # tree is killed first: a stalled git-remote-https / credential helper
    # inherits the capture pipe, and killing git.exe alone left communicate()
    # waiting on that pipe (measured: 20 s past a 3 s timeout).
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)],
                       capture_output=True, timeout=60)
        try:
            out, _ = p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            out = ""
        return 124, f"{out or ''}\nTIMEOUT after {timeout}s: {' '.join(map(str, cmd))}"
    return p.returncode, out or ""


def log(msg):
    line = f"[{dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        open(LOG, "a", encoding="utf-8").write(line + "\n")
    except OSError:
        pass


def alarm(msg):
    log("ALARM: " + msg)
    # 30 Sep 2026: ONE line per alarm. Steps 2/3b embed raw git output, whose
    # newlines split one alarm into several undated lines (miscounted, and
    # daily_check showed a git "hint:" as the newest alarm).
    one = " | ".join(l.strip() for l in str(msg).splitlines() if l.strip())
    try:
        os.makedirs(os.path.dirname(ALARM), exist_ok=True)
        open(ALARM, "a", encoding="utf-8").write(
            f"{dt.datetime.now().isoformat(timespec='seconds')} {one}\n")
    except OSError:
        pass


def step(n, name):
    log(f"STEP {n}: {name}")


def main():
    skip_deploy = "--skip-deploy" in sys.argv
    # 30 Sep 2026: the alarms standing when this run BEGINS; CLOSE PRINT OK
    # proves every one of them resolved (tools/deploy_alarm.py).
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import deploy_alarm
        alarm_snapshot = deploy_alarm.standing_entries(ROOT)
    except Exception as e:
        alarm_snapshot = None
        log(f"  WARNING: deploy alarm snapshot failed ({e!r}) - none will be retired")

    # 1. gates + build (dry run must be READY)
    step(1, "publish gates + build (dry)")
    rc, out = sh([PY, os.path.join(ROOT, "publish.py")])
    if rc != 0 or "[6] READY" not in out:
        log(out[-600:])
        alarm(f"CLOSE PRINT FAILED at step 1 (gates/build): see close_print.log")
        return 1
    log("  gates READY")

    # 2. commit + push (explicit paths only — never -A)
    step(2, "commit + push the printed state")
    for p in COMMIT_PATHS:
        sh(["git", "add", "--", p])
    rc, out = sh(["git", "diff", "--cached", "--name-only", "HEAD"])
    if out.strip():
        rc, out = sh(["git", "commit", "-m",
                      "close print: record and website trees at one commit"])
        if rc != 0:
            alarm(f"CLOSE PRINT FAILED at step 2 (commit): {out[-300:]}")
            return 1
        log("  committed")
    else:
        log("  nothing new to commit")
    rc, out = sh(["git", "push", "origin", "main"])
    if rc != 0:
        alarm(f"CLOSE PRINT FAILED at step 2 (push): {out[-300:]}")
        return 1
    log("  pushed to GitHub")

    # 3. deploy + live-verify
    if skip_deploy:
        step(3, "SKIPPED (--skip-deploy)")
        log("  sites NOT deployed this run")
    else:
        step(3, "deploy both sites + live verify")
        rc, out = sh([PY, os.path.join(ROOT, "publish.py"), "--deploy",
                      "--verify-live"])
        if rc != 0 or "DEPLOYED AND LIVE VERIFIED" not in out:
            log(out[-600:])
            alarm("CLOSE PRINT FAILED at step 3 (deploy/verify): sites may be "
                  "stale or divergent — see close_print.log and DEPLOY_ALARM")
            return 1
        log("  both sites live-verified")
        # 30 Sep 2026: publish's deploy-alarm lines (retired / kept / WARNING)
        # were captured here and thrown away; a failed retire left no trace.
        for l in out.splitlines():
            if "deploy alarm" in l:
                log("  " + l.strip())

    # 3b. commit the pipeline's derived outputs (manifest, hashes, VALIDATION,
    # RESUME, scorecard) so the tree is clean for the alignment check and
    # GitHub holds exactly what the sites serve.
    step("3b", "commit derived outputs + push")
    for p in ["record", "deploy"]:
        sh(["git", "add", "--", p])
    rc, out = sh(["git", "diff", "--cached", "--name-only", "HEAD"])
    if out.strip():
        rc, out = sh(["git", "commit", "-m",
                      "close print: derived outputs of the deployed round"])
        if rc != 0:
            alarm(f"CLOSE PRINT FAILED at step 3b (commit): {out[-300:]}")
            return 1
        rc, out = sh(["git", "push", "origin", "main"])
        if rc != 0:
            alarm(f"CLOSE PRINT FAILED at step 3b (push): {out[-300:]}")
            return 1
        log("  derived outputs committed and pushed")
    else:
        log("  no derived output changes")

    # 4. alignment
    step(4, "alignment check (local == GitHub == live)")
    rc, out = sh([PY, os.path.join(ROOT, "tools", "alignment_check.py")])
    print(out)
    if rc != 0:
        alarm("CLOSE PRINT FAILED at step 4 (alignment): printers disagree")
        return 1

    log("CLOSE PRINT OK — all printers aligned")
    if not skip_deploy:
        try:
            m = deploy_alarm.retire_after_close_print(ROOT, alarm_snapshot)
            if m:
                log(m)
        except Exception as e:
            log(f"  WARNING: standing deploy alarms NOT retired ({e!r}) - "
                "python tools/deploy_alarm.py show")
    return 0


if __name__ == "__main__":
    sys.exit(main())
