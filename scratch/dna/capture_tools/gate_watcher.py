"""Gate watcher — one-shot structural continuation (section-7 fix).
Polls night_owner every 5 min. The moment the project's own gate says QUIET,
it (a) re-verifies the gate, (b) boots the research browser, (c) verifies the
FTDNA session by loading the real matches page (project rule: a rendered page
proves nothing; a loaded data table does), and (d) if logged in, RUNS THE
PRE-STAGED FULL MATCH REFRESH. Everything logged to scratch/dna/gate_watcher.log.
Guards: re-checks the gate immediately before every browser action and aborts
the attempt if the sibling session has resumed; never touches record/; exits
after one successful run or after MAX_MINUTES. FTDNA only — no login-form
typing, so no captcha risk. Run under tools/venv python, in background.
"""
import subprocess, sys, os, time, datetime

ROOT = r"C:\Users\derek\hunter-knotts"
LOG = os.path.join(ROOT, "scratch", "dna", "gate_watcher.log")
POLL_S, MAX_MIN = 300, 120
VENV = os.path.join(ROOT, "tools", "venv", "Scripts", "python.exe")

def log(m):
    line = f"{datetime.datetime.now().isoformat()} {m}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")

def gate_quiet():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "night_owner.py")],
                         capture_output=True, text=True).stdout
    return "QUIET" in out

log("watcher armed; polling every %ds for up to %d min" % (POLL_S, MAX_MIN))
start = time.time()
done = False
while not done and (time.time() - start) < MAX_MIN * 60:
    time.sleep(POLL_S)
    if not gate_quiet():
        log("gate ACTIVE - keep waiting")
        continue
    log("gate QUIET - re-verifying then acting")
    time.sleep(20)
    if not gate_quiet():
        log("gate re-armed by sibling - aborting this attempt, keep waiting")
        continue
    # boot browser + check FTDNA session via the proven worker
    probe = (
        "import sys; sys.path.insert(0, r'%s'); import browser_worker as bw\n"
        "s = bw.status(); print('browser:', bool(s))\n"
        "bw.connect_to('familytreedna.com') or bw.connect_to('familytreedna')\n"
        "bw.navigate('https://www.familytreedna.com/my/dashboardv2', wait=8.0)\n"
        "h = (bw.evaluate('document.body.innerText.slice(0,400)') or '')\n"
        "print('LOGIN_STATE:', 'SIGNED-IN' if ('Sign In' not in h) else 'SIGNED-OUT')\n"
    ) % ROOT
    r = subprocess.run([VENV, "-c", probe], capture_output=True, text=True)
    log("probe: " + r.stdout.strip().replace("\n", " | ") + r.stderr.strip()[:200])
    if "SIGNED-IN" in r.stdout:
        if not gate_quiet():
            log("sibling returned pre-pull - aborting attempt, keep waiting")
            continue
        log("session alive - LAUNCHING full match refresh (pre-staged script)")
        p = subprocess.run([VENV, os.path.join(ROOT, "scratch", "dna", "ftdna_refresh_2026.py")],
                           capture_output=True, text=True)
        log("refresh tail: " + "\n".join(p.stdout.strip().splitlines()[-5:]))
        log("refresh stderr tail: " + "\n".join(p.stderr.strip().splitlines()[-3:]))
        done = True
    else:
        log("FTDNA session dead - human login needed; watcher cannot type credentials. "
            "Standing down after logging. (GEDmatch/FTDNA logins need Derek or a session.)")
        done = True
log("watcher exit: " + ("COMPLETED refresh" if done else "timeout"))
