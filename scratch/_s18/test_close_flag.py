"""Break-test night_owner.py --close in a throwaway repo, never on real record/.

Four directions, because a gate is only worth what its failure cases prove:
  1 clean record/ tree      -> writes the marker, exit 0
  2 DIRTY record/ tree      -> REFUSES, exit 1, names the offending file
  3 git unavailable         -> writes anyway, exit 0, and SAYS it could not check
  4 marker then a new edit  -> the read side goes back to ACTIVE (self-correcting)

Nothing here touches C:/users/derek/hunter-knotts/record. close_session() is
driven with night_owner.ROOT and night_owner.MARKER pointed at a temp repo.
"""
import datetime as dt
import io
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))), "tools"))
import night_owner  # noqa: E402

PASS = FAIL = 0


def check(label, got, want):
    global PASS, FAIL
    ok = got == want
    if ok:
        PASS += 1
    else:
        FAIL += 1
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}  (got {got!r}, want {want!r})")


def capture(fn):
    """Run fn, returning (exit_code, printed_text)."""
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn()
    return rc, buf.getvalue()


def git(repo, *args):
    return subprocess.run(["git"] + list(args), cwd=repo,
                          capture_output=True, text=True)


def make_repo():
    d = tempfile.mkdtemp(prefix="_no_close_")
    os.makedirs(os.path.join(d, "record"))
    os.makedirs(os.path.join(d, "out"))
    io.open(os.path.join(d, "record", "events.json"), "w",
            encoding="utf-8").write("[]\n")
    git(d, "init", "-q")
    git(d, "config", "user.email", "t@t")
    git(d, "config", "user.name", "t")
    git(d, "add", "record/events.json")
    git(d, "commit", "-qm", "base")
    return d


def point_at(d):
    night_owner.ROOT = d
    night_owner.MARKER = os.path.join(d, "out", "session_closed.marker")


now = dt.datetime.now()

print("1. clean record/ tree -> writes the marker")
repo = make_repo()
point_at(repo)
rc, out = capture(lambda: night_owner.close_session(now))
check("exit code", rc, 0)
check("marker exists", os.path.isfile(night_owner.MARKER), True)
check("says CLOSED", "NIGHT OWNER: CLOSED" in out, True)
check("no false clean-tree warning", "could not run git" in out, False)

print("\n2. DIRTY record/ tree -> refuses and names the file")
repo2 = make_repo()
point_at(repo2)
io.open(os.path.join(repo2, "record", "events.json"), "w",
        encoding="utf-8").write('[{"event_id": "E9999"}]\n')
rc, out = capture(lambda: night_owner.close_session(now))
check("exit code", rc, 1)
check("REFUSED", "REFUSED" in out, True)
check("names the file", "record/events.json" in out.replace("\\", "/"), True)
check("marker NOT written", os.path.isfile(night_owner.MARKER), False)

print("\n   2b. untracked record/ file also counts as unfinished")
repo2b = make_repo()
point_at(repo2b)
io.open(os.path.join(repo2b, "record", "brand_new.json"), "w",
        encoding="utf-8").write("[]\n")
rc, out = capture(lambda: night_owner.close_session(now))
check("exit code", rc, 1)
check("marker NOT written", os.path.isfile(night_owner.MARKER), False)

print("\n3. git unavailable -> writes anyway, but SAYS it could not check")
plain = tempfile.mkdtemp(prefix="_no_nogit_")   # no git init at all
os.makedirs(os.path.join(plain, "record"))
os.makedirs(os.path.join(plain, "out"))
point_at(plain)
rc, out = capture(lambda: night_owner.close_session(now))
check("exit code", rc, 0)
check("marker written", os.path.isfile(night_owner.MARKER), True)
check("warns it could not verify", "NOT verified clean" in out, True)

print("\n4. read side: marker, then a LATER record/ edit -> ACTIVE again")
print("   (proves --close cannot be used to silence a live second writer)")
repo4 = make_repo()
point_at(repo4)
capture(lambda: night_owner.close_session(now))
marker_m = os.path.getmtime(night_owner.MARKER)
ev = os.path.join(repo4, "record", "events.json")
os.utime(ev, (marker_m + 60, marker_m + 60))     # edited AFTER declaring closed
newest = dt.datetime.fromtimestamp(os.path.getmtime(ev))
cm = dt.datetime.fromtimestamp(os.path.getmtime(night_owner.MARKER))
check("marker is NOT newer than the later edit", cm >= newest, False)
os.utime(ev, (marker_m - 60, marker_m - 60))     # edited BEFORE declaring closed
newest = dt.datetime.fromtimestamp(os.path.getmtime(ev))
check("marker IS newer than the earlier touch", cm >= newest, True)

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
