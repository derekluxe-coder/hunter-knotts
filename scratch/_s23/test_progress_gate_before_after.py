"""Before/after for the progress gate's record-change scoping (27 Sep 2026).

Loads the OLD gate (the newest committed version that predates record_changes -
not HEAD, which the checkpoint hook keeps moving) and the WORKING gate, runs
both on the same throwaway git repos (asserted), then shows what each charges
on this project's real repo against a real session baseline (informational,
not asserted - the real repo's state changes). Writes nothing in the project.

    python scratch/_s23/test_progress_gate_before_after.py [<session_id>]
"""
import importlib.util, json, os, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / ".claude" / "hooks" / "progress_gate_v2.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def git(root, *a):
    return subprocess.run(["git", *a], cwd=str(root), capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def old_changes(old, baseline, root):
    old.PROJECT_ROOT = Path(root)          # the old function reads this global
    return old.session_record_changes(baseline)


def main():
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    # NOT HEAD: the checkpoint hook commits every edit to the gate as it is
    # made, so HEAD already holds (a stage of) the new code - the first run of
    # this script compared the new gate against itself. The OLD gate is the
    # newest committed version that predates record_changes().
    revs = subprocess.run(["git", "log", "--format=%h", "--", ".claude/hooks/progress_gate_v2.py"],
                          cwd=str(ROOT), capture_output=True, text=True, check=True).stdout.split()
    src = old_rev = None
    for rev in revs:
        s = subprocess.run(["git", "show", rev + ":.claude/hooks/progress_gate_v2.py"], cwd=str(ROOT),
                           capture_output=True, text=True, encoding="utf-8", env=env, check=True).stdout
        if "def record_changes(" not in s:
            src, old_rev = s, rev
            break
    print("OLD gate = committed version at %s (newest without record_changes)\n" % old_rev)
    tmpd = Path(tempfile.mkdtemp(prefix="pg_before_"))
    (tmpd / "progress_gate_v2_old.py").write_text(src, encoding="utf-8")
    old = load(tmpd / "progress_gate_v2_old.py", "pg_old")
    new = load(HOOK, "pg_new")
    sb = load(HOOK.with_name("session-baseline.py"), "sb")

    def repo():
        r = Path(tempfile.mkdtemp(prefix="pg_fix_"))
        git(r, "init", "-q"); git(r, "config", "user.email", "t@l"); git(r, "config", "user.name", "t")
        git(r, "config", "core.autocrlf", "false")
        (r / "record").mkdir()
        for f in ("readings.json", "events.json"):
            p = r / "record" / f; p.write_text("v1\n"); os.utime(p, (time.time() - 600,) * 2)
        git(r, "add", "--", "record"); git(r, "commit", "-qm", "init")
        for f in ("readings.json", "events.json"):     # an EARLIER session's uncommitted edits
            p = r / "record" / f; p.write_text("v2\n"); os.utime(p, (time.time() - 300,) * 2)
        b = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "ts_epoch": time.time(),
             "head": git(r, "rev-parse", "HEAD").strip(), "porcelain": git(r, "status", "--porcelain"),
             "record_dirty_sha256": sb.record_dirty_fingerprints(r)}
        return r, b

    rows = []
    r, b = repo()
    git(r, "add", "--", "record"); git(r, "commit", "-qm", "checkpoint")
    rows.append(("checkpoint commits pre-existing dirt; session touches nothing", False, r, b))
    r, b = repo()
    p = r / "record" / "readings.json"; p.write_text("v3\n"); os.utime(p, (time.time() + 30,) * 2)
    rows.append(("session edits an already-dirty file, does not commit", True, r, b))
    r, b = repo()
    p = r / "record" / "events.json"; p.write_text("v1\n"); os.utime(p, (time.time() + 30,) * 2)
    rows.append(("session reverts an already-dirty file to its committed text", True, r, b))

    ok = True
    print("%-66s %-8s %-8s %-8s" % ("fixture", "truth", "OLD", "NEW"))
    for name, truth, r, b in rows:
        o = old_changes(old, b, r)
        n = new.session_record_changes(b, r)
        ok = ok and (n == truth)
        print("%-66s %-8s %-8s %-8s%s" % (name, truth, o, n, "" if o == truth else "   <- old gate WRONG"))

    sid = sys.argv[1] if len(sys.argv) > 1 else None
    if sid:
        base = json.load(open(ROOT / ".claude" / "session-state" / (sid + ".json"), encoding="utf-8"))
        print("\nREAL repo, baseline of session %s (taken %s, %s):" % (
            sid[:8], base.get("ts"), "fingerprinted" if "record_dirty_sha256" in base else "LEGACY, no fingerprints"))
        pre = sorted(n for n in new.porcelain_names(base.get("porcelain", "")) if n.startswith("record/"))
        print("  record/ files already uncommitted at session start:", pre)
        old.PROJECT_ROOT = ROOT
        diff = subprocess.run(["git", "diff", "--name-only", base["head"], "HEAD"], cwd=str(ROOT),
                              capture_output=True, text=True).stdout.split()
        old_charged = sorted(n for n in diff if n.startswith("record/") and Path(n).name not in old.DERIVED_RECORD_FILES)
        print("  OLD gate charges (diff since start head):", old_charged)
        print("  NEW gate charges:", new.record_changes(base, ROOT))
    print("TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
