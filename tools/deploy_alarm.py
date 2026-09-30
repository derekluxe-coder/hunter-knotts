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

ENTRIES, NOT LINES. An alarm is a dated line plus any undated lines under it
(close_print used to embed raw git output with its newlines; it now writes one
line). An undated line with nothing dated above it opens an undated entry.

KINDS - parsed ONLY from the writer's own prefix after the timestamp, never
from text embedded after it - and WHAT RESOLVES EACH:
  halfdeploy  "HALF-DEPLOY:"                  any live verification of both
                                              sites (publish --verify-live too)
  deploy      close print step 1 (gates) / 3  a live-verified publish --deploy
  push        step 2 / 3b "(push)"            that deploy AND nothing unpushed
  commit      step 2 / 3b "(commit)"          that deploy AND nothing unpushed
                                              AND close_print's paths all clean
  alignment   step 4                          only CLOSE PRINT OK, or by hand
  other       anything else                   only CLOSE PRINT OK, or by hand
CLOSE PRINT OK (gates, commit, push, deploy, verify, alignment all passed)
retires every kind. A deploy with --i-know-the-tree-is-dirty retires nothing.

ONLY WHAT WAS CHECKED IS RETIRED. Callers snapshot the standing entries BEFORE
the work that proves them (the upload, the live verify, the close print, the
manual checks); an entry appended afterwards stays standing. retire() holds an
exclusive lock (a stale one, over 15 min old, is taken over), RENAMES the
alarm file first (os.rename: on Windows it refuses while a writer holds the
file, with nothing changed), so a writer appending mid-retire lands in a fresh
alarm file; entries are MOVED to scratch/night/DEPLOY_ALARM.resolved.log with
the evidence - never deleted. standing_entries() also reads a leftover
DEPLOY_ALARM.txt.retiring and re-reads until the two files are stable, so a
crash at any point leaves every alarm visible (at worst logged or shown twice,
never lost).

  python tools/deploy_alarm.py show
  python tools/deploy_alarm.py retire --evidence "what proves it resolved"
      REFUSES unless: every entry is dated; the published RESUME was computed
      on a day strictly after the newest entry (alignment entries excepted -
      for those, ALIGNED now is the proof); nothing is unpushed when a push or
      commit entry is among them, and close_print's paths are clean for a
      commit entry; and alignment_check.py reads ALIGNED now.
  python tools/deploy_alarm.py --selftest
"""

import datetime as dt
import importlib.util
import os
import re
import subprocess
import sys
import time
from collections import Counter

os.environ["PYTHONUTF8"] = "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATED = re.compile(r"(\d{4}-\d{2}-\d{2})")
_HEAD = re.compile(r"^\S+\s+(?:(HALF-DEPLOY)\b|CLOSE PRINT FAILED at step (\w+) \((\w+))")
MIN_EVIDENCE = 20
LOCK_STALE_SEC = 900
DEPLOY_RESOLVES = ("halfdeploy", "deploy")


def paths(root=ROOT):
    night = os.path.join(root, "scratch", "night")
    alarm = os.path.join(night, "DEPLOY_ALARM.txt")
    return alarm, os.path.join(night, "DEPLOY_ALARM.resolved.log"), alarm + ".retiring"


def _read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        return f.read()


def entries_of(text):
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if _DATED.match(line) or not out:
            out.append(line.rstrip())        # a dated line opens an entry
        else:
            out[-1] += "\n" + line.rstrip()  # an undated one continues the last
    return out


def entry_date(entry):
    m = _DATED.match(entry)
    return dt.date.fromisoformat(m.group(1)) if m else None


def kind(entry):
    m = _HEAD.match(entry)
    if not m:
        return "other"
    if m.group(1):
        return "halfdeploy"
    step, what = m.group(2), m.group(3)
    if step in ("1", "3"):
        return "deploy"
    if step in ("2", "3b"):
        return "push" if what == "push" else "commit"
    return "alignment" if step == "4" else "other"


def standing_entries(root=ROOT):
    alarm, _, pend = paths(root)
    for _ in range(20):
        p1, a, p2 = _read(pend), _read(alarm), _read(pend)
        if p1 == p2:
            break
        time.sleep(0.05)
    return entries_of(p2) + entries_of(a)


def standing(root=ROOT):
    return standing_entries(root)


def newest(entries):
    """The newest dated entry (undated ones sort last, as the least known)."""
    if not entries:
        return None
    dated = [e for e in entries if entry_date(e)]
    return max(dated, key=lambda e: e[:19]) if dated else entries[-1]


def _after_rename(alarm, pend):
    """Test seam: a no-op in production."""


def _lock(root):
    lock = paths(root)[0] + ".lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:
            age = time.time() - os.path.getmtime(lock)
        except OSError:
            age = 0.0
        if age < LOCK_STALE_SEC:
            raise RuntimeError(f"another retire holds {lock} ({int(age)} s old) - nothing changed")
        os.remove(lock)  # its holder died; alarms were never at risk, only blocked
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, f"{os.getpid()} {dt.datetime.now().isoformat(timespec='seconds')}\n".encode())
    os.close(fd)
    return lock


def retire(evidence, root=ROOT, only=None, now=None):
    """Move entries to the resolved log. only=None moves every entry present;
    otherwise only entries in `only` (a snapshot, multiset). Returns (moved, kept)."""
    alarm, resolved, pend = paths(root)
    if only is not None and not only:
        return [], []
    lock = _lock(root)
    try:
        # 0. a leftover from a crashed retire rejoins the alarm file first
        if os.path.exists(pend):
            left = _read(pend)
            if left.strip():
                with open(alarm, "a", encoding="utf-8") as f:
                    f.write(left if left.endswith("\n") else left + "\n")
            os.remove(pend)
        if not os.path.exists(alarm):
            return [], []
        # 1. rename FIRST (never overwrites): later appends create a fresh file
        os.rename(alarm, pend)
        _after_rename(alarm, pend)
        text = _read(pend)
        budget = Counter(only) if only is not None else None
        moved, kept = [], []
        for e in entries_of(text):
            if budget is None or budget[e] > 0:
                moved.append(e)
                if budget is not None:
                    budget[e] -= 1
            else:
                kept.append(e)
        stamp = (now or dt.datetime.now()).isoformat(timespec="seconds")
        if moved:
            with open(resolved, "a", encoding="utf-8") as f:
                f.write(f"{stamp} RETIRED {len(moved)} alarm(s). Evidence: {evidence}\n")
                for e in moved:
                    for l in e.splitlines():
                        f.write(f"    {l}\n")
        # anything a writer managed to add to the renamed file after we read it
        late = _read(pend)
        extra = late[len(text):] if late.startswith(text) else ""
        back = kept + entries_of(extra)
        if back:
            with open(alarm, "a", encoding="utf-8") as f:
                for e in back:
                    f.write(e + "\n")
        os.remove(pend)
        return moved, back
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def _git(root, args):
    try:
        p = subprocess.run(["git"] + args, cwd=root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        return p.returncode, p.stdout
    except Exception:
        return 1, ""


def _unpushed(root=ROOT):
    rc, out = _git(root, ["rev-list", "--count", "origin/main..HEAD"])
    try:
        return int(out.strip()) if rc == 0 else None
    except ValueError:
        return None


def _commit_paths():
    """close_print's own step-2 path list, read from the file it lives in."""
    try:
        spec = importlib.util.spec_from_file_location(
            "_close_print_paths", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                               "close_print.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return list(mod.COMMIT_PATHS)
    except Exception:
        return None


def _uncommitted(root=ROOT, pathspec=None):
    pathspec = pathspec if pathspec is not None else _commit_paths()
    if not pathspec:
        return None
    rc, out = _git(root, ["status", "--porcelain", "--"] + pathspec)
    return len([l for l in out.splitlines() if l.strip()]) if rc == 0 else None


def _head(root=ROOT):
    rc, out = _git(root, ["rev-parse", "--short=10", "HEAD"])
    return out.strip() if rc == 0 and out.strip() else "?"


def retire_after_verified_deploy(root, snapshot, argv, unpushed_fn=_unpushed,
                                 uncommitted_fn=_uncommitted, head_fn=_head, now=None):
    """publish.py calls this after DEPLOYED AND LIVE VERIFIED. Returns a line to print."""
    if snapshot is None:
        return "  deploy alarms: no pre-deploy snapshot - nothing retired"
    if not snapshot:
        return ""
    if "--i-know-the-tree-is-dirty" in argv:
        return (f"  deploy alarms: {len(snapshot)} kept - a dirty-tree deploy proves "
                "nothing about git")
    kinds = {kind(e) for e in snapshot}
    n_unpushed = unpushed_fn(root) if kinds & {"push", "commit"} else None
    n_dirty = uncommitted_fn(root) if "commit" in kinds else None
    proven = [e for e in snapshot
              if kind(e) in DEPLOY_RESOLVES
              or (kind(e) == "push" and n_unpushed == 0)
              or (kind(e) == "commit" and n_unpushed == 0 and n_dirty == 0)]
    if not proven:
        return (f"  deploy alarms: {len(snapshot)} standing, none of a kind this deploy "
                "resolves - kept")
    moved, _ = retire(f"publish.py --deploy: both sites deployed and live-verified at HEAD "
                      f"{head_fn(root)}; unpushed={n_unpushed}; uncommitted={n_dirty}",
                      root=root, only=proven, now=now)
    left = len(snapshot) - len(moved)
    return (f"  retired {len(moved)} deploy alarm(s) -> scratch/night/DEPLOY_ALARM.resolved.log"
            + (f"; {left} kept (not a kind this deploy proves)" if left else ""))


def retire_after_live_verify(root, snapshot, head_fn=_head, now=None):
    """publish.py --verify-live (verify only) calls this after LIVE VERIFIED:
    both sites verified live resolves a HALF-DEPLOY and nothing else."""
    if not snapshot:
        return "" if snapshot is not None else "  deploy alarms: no snapshot - nothing retired"
    proven = [e for e in snapshot if kind(e) == "halfdeploy"]
    if not proven:
        return ""
    moved, _ = retire(f"publish.py --verify-live: both sites live-verified at HEAD {head_fn(root)}",
                      root=root, only=proven, now=now)
    return f"  retired {len(moved)} HALF-DEPLOY alarm(s) -> scratch/night/DEPLOY_ALARM.resolved.log"


def retire_after_close_print(root, snapshot, head_fn=_head, now=None):
    """close_print.py calls this on CLOSE PRINT OK: every step passed, so every
    entry that stood when it began is resolved."""
    if not snapshot:
        return "" if snapshot is not None else "  deploy alarms: no snapshot - nothing retired"
    moved, _ = retire(f"close_print.py: CLOSE PRINT OK at HEAD {head_fn(root)} - gates READY, "
                      "committed, pushed, deployed, live-verified, alignment ALIGNED",
                      root=root, only=list(snapshot), now=now)
    return f"  retired {len(moved)} deploy alarm(s) -> scratch/night/DEPLOY_ALARM.resolved.log"


def _resume_computed(root=ROOT):
    text = _read(os.path.join(root, "deploy", "main", "record", "RESUME.md"))
    m = re.search(r"Computed\s+(\d{4}-\d{2}-\d{2})", text)
    return dt.date.fromisoformat(m.group(1)) if m else None


def _alignment(root=ROOT):
    p = subprocess.run([sys.executable, os.path.join(root, "tools", "alignment_check.py")],
                       cwd=root, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def manual_retire(evidence, root=ROOT, align=_alignment, unpushed_fn=_unpushed,
                  uncommitted_fn=_uncommitted, now=None):
    """Returns (count, message). count is None when refused."""
    snap = standing_entries(root)
    if not snap:
        return 0, "no standing deploy alarm"
    ev = (evidence or "").strip()
    if len(ev) < MIN_EVIDENCE:
        return None, (f"REFUSED: --evidence must say what proves the alarm resolved "
                      f"(at least {MIN_EVIDENCE} characters)")
    dates = [entry_date(e) for e in snap]
    if None in dates:
        return None, ("REFUSED: an alarm entry has no leading date, so no later deploy "
                      "can be shown to post-date it; resolve it by hand")
    gated = [entry_date(e) for e in snap if kind(e) != "alignment"]
    computed = _resume_computed(root)
    if gated:
        if computed is None:
            return None, "REFUSED: deploy/main/record/RESUME.md carries no Computed date"
        if computed <= max(gated):
            return None, (f"REFUSED: the published RESUME was computed {computed}, not after "
                          f"the newest non-alignment alarm ({max(gated)}). A live-verified "
                          "publish --deploy retires halfdeploy/deploy kinds by itself, "
                          "--verify-live retires HALF-DEPLOY, and CLOSE PRINT OK retires "
                          "every kind")
    kinds = {kind(e) for e in snap}
    if kinds & {"push", "commit"}:
        n = unpushed_fn(root)
        if n != 0:
            return None, (f"REFUSED: a commit/push alarm stands and the unpushed count is "
                          f"{n} (must be 0) - push first")
    if "commit" in kinds:
        n = uncommitted_fn(root)
        if n != 0:
            return None, (f"REFUSED: a commit alarm stands and close_print's paths have {n} "
                          "uncommitted change(s) (must be 0) - commit first")
    rc, out = align(root)
    if rc != 0 or "ALIGNED" not in out or "MISALIGNED" in out:
        return None, "REFUSED: alignment_check.py does not read ALIGNED now:\n" + out[-800:]
    moved, kept = retire(f"{ev} | checked: alignment_check ALIGNED; published RESUME "
                         f"computed {computed}; kinds {sorted(kinds)}", root=root,
                         only=snap, now=now)
    msg = f"retired {len(moved)} alarm(s) -> {paths(root)[1]}"
    if kept:
        msg += f"; {len(kept)} appended during the checks left standing"
    return len(moved), msg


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
        a, _, p = paths(root)
        for f in (a, p, a + ".lock"):
            if os.path.exists(f):
                os.remove(f)
        if alarm_text is not None:
            open(a, "w", encoding="utf-8").write(alarm_text)
        rp = os.path.join(root, "deploy", "main", "record", "RESUME.md")
        if computed:
            open(rp, "w", encoding="utf-8").write(f"head\nComputed {computed} by publish.py.\n")
        elif os.path.exists(rp):
            os.remove(rp)

    aligned = lambda root: (0, "ALIGNED — local == GitHub == both live sites")
    zero = lambda root: 0
    h = lambda r: "abc1234567"
    S1 = "2026-09-26T06:46:52 CLOSE PRINT FAILED at step 1 (gates/build): see close_print.log"
    HD = "2026-09-26T07:00:00 HALF-DEPLOY: main deployed, share FAILED"
    PUSH = ("2026-09-26T08:00:00 CLOSE PRINT FAILED at step 2 (push): To github.com:x.git\n"
            " ! [rejected]        main -> main (non-fast-forward)\n"
            "hint: Updates were rejected because the tip of your current branch is behind")
    COMMIT = "2026-09-26T08:30:00 CLOSE PRINT FAILED at step 3b (commit): fatal: Unable to create index.lock"
    S4 = "2026-09-26T09:00:00 CLOSE PRINT FAILED at step 4 (alignment): printers disagree"
    OTHER = "2026-09-26T10:00:00 something a future writer says"
    two = S1 + "\n\n" + HD + "\n"
    ev = "publish.py --deploy: both sites deployed and live-verified"

    print("-- entries and kinds")
    ents = entries_of(S1 + "\n" + PUSH + "\n" + S4 + "\n")
    check(len(ents) == 3 and ents[1].count("\n") == 2,
          "a multi-line git alarm is ONE entry (its undated lines are continuations)")
    check([kind(e) for e in ents] == ["deploy", "push", "alignment"] and kind(HD) == "halfdeploy"
          and kind(COMMIT) == "commit" and kind("2026-09-26 CLOSE PRINT FAILED at step 2 (commit): x") == "commit"
          and kind("2026-09-26 CLOSE PRINT FAILED at step 3b (push): x") == "push"
          and kind("2026-09-26 CLOSE PRINT FAILED at step 3 (deploy/verify)") == "deploy"
          and kind("2026-09-26 CLOSE PRINT FAILED at step 5 (x)") == "other" and kind(OTHER) == "other",
          "kinds: HALF-DEPLOY, step1/3 deploy, push/commit by what failed, step4 alignment, else other")
    check(kind("2026-09-26T08:00:00 CLOSE PRINT FAILED at step 2 (push): remote says HALF-DEPLOY: x") == "push"
          and kind("2026-09-26T08:00:00 note | CLOSE PRINT FAILED at step 1 (gates)") == "other"
          and kind(OTHER + "\nHALF-DEPLOY: main deployed") == "other"
          and kind("2026-09-26T07:00:00 half-deploy: lower case") == "other",
          "kind reads ONLY the writer's prefix, never embedded text or continuation lines")
    check(entries_of("orphan one\norphan two\n" + S1 + "\n") == ["orphan one\norphan two", S1]
          and len(entries_of(S1 + "\nsee the log of 2026-09-20 for why\n")) == 1,
          "undated top lines form one entry; a mid-line date does not open an entry")
    check(newest([S4, S1, "undated"]) == S4 and newest([S1, PUSH]).startswith(PUSH[:19]),
          "newest() picks the latest DATED entry, never a continuation line")

    print("-- retire()")
    with tempfile.TemporaryDirectory() as root:
        alarm, resolved, pend = paths(root)
        make(root)
        check(retire(ev, root) == ([], []) and not os.path.exists(resolved)
              and not os.path.exists(alarm + ".lock"),
              "no alarm file: retires nothing, writes no log, leaves no lock")
        make(root, "\n  \n")
        moved, kept = retire(ev, root)
        check(moved == [] and not os.path.exists(alarm) and not os.path.exists(pend),
              "blank-only alarm file: retires nothing, leaves nothing behind")
        make(root, two)
        moved, kept = retire(ev, root)
        log1 = _read(resolved)
        check(len(moved) == 2 and not os.path.exists(alarm) and not os.path.exists(pend),
              "two entries (and a blank) retired as two; alarm and .retiring gone")
        check("RETIRED 2 alarm(s)" in log1 and ev in log1 and "CLOSE PRINT FAILED" in log1
              and "HALF-DEPLOY" in log1, "the resolved log holds the evidence and both entries")
        check(retire(ev, root) == ([], []) and _read(resolved) == log1,
              "a second retire with nothing standing is a no-op")
        open(alarm, "w", encoding="utf-8").write(S4 + "\n")
        retire("second evidence, different words", root)
        log2 = _read(resolved)
        check(log2.startswith(log1) and "second evidence" in log2 and "step 4" in log2,
              "the resolved log is APPEND-ONLY: a second retire keeps the first intact")

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved, pend = paths(root)
        make(root, S1 + "\n" + HD + "\n" + S4 + "\n")
        moved, kept = retire(ev, root, only=[S1, HD])
        check(len(moved) == 2 and standing(root) == [S4],
              "only= moves exactly the snapshot and leaves other entries standing")
        make(root, S1 + "\n" + S1 + "\n")
        moved, kept = retire(ev, root, only=[S1])
        check(len(moved) == 1 and standing(root) == [S1],
              "only= is a multiset: one snapshotted copy retires one of two identical lines")
        make(root, S1 + "\n")
        check(retire(ev, root, only=[]) == ([], []) and standing(root) == [S1],
              "only=[] retires nothing and does not touch the file")

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved, pend = paths(root)
        make(root, two)
        late_new = "2026-09-30T09:00:00 HALF-DEPLOY: appended to a FRESH file after the rename"
        late_old = "2026-09-30T09:00:01 HALF-DEPLOY: appended to the RENAMED file after the read"
        g = globals()
        real_seam, real_read = g["_after_rename"], g["_read"]
        state = {"n": 0}

        def racing_read(path):
            text = real_read(path)
            if path == pend:
                state["n"] += 1
                if state["n"] == 1:  # after the main read, a writer still appends
                    open(pend, "a", encoding="utf-8").write(late_old + "\n")
            return text
        g["_after_rename"] = lambda a, p: open(a, "a", encoding="utf-8").write(late_new + "\n")
        g["_read"] = racing_read
        try:
            moved, kept = retire(ev, root, only=[S1, HD])
        finally:
            g["_after_rename"], g["_read"] = real_seam, real_read
        st = standing(root)
        check(len(moved) == 2 and late_new in st and late_old in st and len(st) == 2,
              "appends mid-retire (to the fresh file AND to the renamed one) stay standing")
        check(late_new not in _read(resolved) and late_old not in _read(resolved),
              "...and are NOT written to the resolved log as retired")

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved, pend = paths(root)
        make(root, two)
        open(alarm + ".lock", "w").write("123 held\n")
        try:
            retire(ev, root)
            blocked = False
        except RuntimeError:
            blocked = True
        check(blocked and standing(root) == [S1, HD] and not os.path.exists(resolved),
              "a FRESH lock (another retire running) blocks: nothing changes")
        old = time.time() - LOCK_STALE_SEC - 60
        os.utime(alarm + ".lock", (old, old))
        moved, _ = retire(ev, root)
        check(len(moved) == 2 and not os.path.exists(alarm + ".lock"),
              "a STALE lock (its holder died) is taken over, and released after")
        make(root, two)
        open(pend, "w", encoding="utf-8").write("2026-09-25T01:00:00 HALF-DEPLOY: from a crash\n")
        real_rename = os.rename

        def rename_no_clobber(a, b):
            if os.path.exists(b):
                raise FileExistsError(b)
            return real_rename(a, b)
        os.rename = rename_no_clobber
        try:
            moved, _ = retire(ev, root)
        finally:
            os.rename = real_rename
        check(len(moved) == 3 and not os.path.exists(pend) and standing(root) == [],
              "a crash leftover AND a fresh alarm file: both absorbed, nothing clobbered or lost")

    with tempfile.TemporaryDirectory() as root:
        alarm, resolved, pend = paths(root)
        make(root, two)
        real_remove = os.remove
        os.remove = lambda p: (_ for _ in ()).throw(OSError("simulated crash"))
        try:
            try:
                retire(ev, root)
                crashed = False
            except OSError:
                crashed = True
        finally:
            os.remove = real_remove
        check(crashed and len(standing(root)) >= 2,
              "a crash before the final removal leaves every alarm VISIBLE (fail-safe)")
        make(root, two)
        os.rename(alarm, pend)  # as if a retire died right after its rename
        open(alarm, "w", encoding="utf-8").write("orphan undated line in the fresh file\n")
        st = standing(root)
        check(st == [S1, HD, "orphan undated line in the fresh file"],
              "a leftover .retiring is counted, and each file is parsed on its own")
        make(root, two)
        log_before = _read(resolved)
        real_rename = os.rename
        os.rename = lambda a, b: (_ for _ in ()).throw(PermissionError("writer holds the file"))
        try:
            try:
                retire(ev, root)
                ok = False
            except PermissionError:
                ok = True
        finally:
            os.rename = real_rename
        check(ok and standing(root) == [S1, HD] and _read(resolved) == log_before
              and not os.path.exists(alarm + ".lock"),
              "a refused rename (file held open) changes nothing, logs nothing, frees the lock")

    with tempfile.TemporaryDirectory() as root:
        make(root, two)
        alarm, _, pend = paths(root)
        g = globals()
        real_read = g["_read"]
        calls = {"n": 0}

        def moving_read(path):  # a retire renames between our two reads of pend
            calls["n"] += 1
            if calls["n"] == 1 and os.path.exists(alarm):
                os.rename(alarm, pend)
                return ""
            return real_read(path)
        g["_read"] = moving_read
        try:
            st = standing_entries(root)
        finally:
            g["_read"] = real_read
        check(st == [S1, HD], "standing_entries re-reads until stable: a concurrent rename never shows 0")
        make(root, None)
        open(pend, "w", encoding="utf-8").write(S1 + "\n" + HD + "\n")  # a retire mid-flight
        calls = {"n": 0}

        def finishing_read(path):  # between our reads, that retire moves S1 and puts HD back
            calls["n"] += 1
            text = real_read(path)
            if calls["n"] == 2 and path == alarm:
                open(alarm, "w", encoding="utf-8").write(HD + "\n")
                os.remove(pend)
            return text
        g["_read"] = finishing_read
        try:
            st = standing_entries(root)
        finally:
            g["_read"] = real_read
        check(st == [HD], "a retire finishing between the two reads is re-read, never shown as 0")

    print("-- the real git probes")
    with tempfile.TemporaryDirectory() as tmp:
        def git(*a, cwd):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                                   "init.defaultBranch=main"] + list(a), cwd=cwd,
                                  capture_output=True, text=True, timeout=60)
        bare, work = os.path.join(tmp, "o.git"), os.path.join(tmp, "w")
        git("init", "--bare", bare, cwd=tmp)
        git("clone", bare, work, cwd=tmp)
        git("checkout", "-b", "main", cwd=work)
        check(_unpushed(work) is None, "no origin/main ref yet: unpushed is None (unknown), not 0")
        open(os.path.join(work, "a.txt"), "w").write("1")
        git("add", "a.txt", cwd=work)
        git("commit", "-m", "one", cwd=work)
        git("push", "origin", "main", cwd=work)
        open(os.path.join(work, "a.txt"), "w").write("2")
        git("commit", "-am", "two", cwd=work)
        check(_unpushed(work) == 1, "one local commit not pushed: unpushed == 1")
        git("push", "origin", "main", cwd=work)
        check(_unpushed(work) == 0, "after the push: unpushed == 0")
        check(_uncommitted(work, ["a.txt"]) == 0, "clean pathspec: uncommitted == 0")
        open(os.path.join(work, "a.txt"), "w").write("3")
        check(_uncommitted(work, ["a.txt"]) == 1 and _uncommitted(work, ["b.txt"]) == 0,
              "a dirty file counts only inside its pathspec")
        check(_uncommitted(work, []) is None, "an empty pathspec is unknown (None), never 'clean'")
        nogit = os.path.join(tmp, "not_a_repo")
        os.makedirs(nogit)
        check(_uncommitted(nogit, ["a.txt"]) is None and _unpushed(nogit) is None,
              "git failing (not a repository) is unknown (None), never 'clean' or 0")
        cp = _commit_paths()
        check(bool(cp) and "record" in cp and "NEXT_SESSION.md" in cp,
              "close_print's own COMMIT_PATHS are read from close_print.py")

    print("-- retire_after_verified_deploy()")
    with tempfile.TemporaryDirectory() as root:
        make(root, S1 + "\n" + HD + "\n" + PUSH + "\n" + COMMIT + "\n" + S4 + "\n" + OTHER + "\n")
        msg = retire_after_verified_deploy(root, standing(root), ["publish.py", "--deploy"],
                                           unpushed_fn=lambda r: 3, uncommitted_fn=zero, head_fn=h)
        check([kind(e) for e in standing(root)] == ["push", "commit", "alignment", "other"]
              and "4 kept" in msg,
              "unpushed commits: deploy kinds retire; push, commit, alignment, other stay")
        msg = retire_after_verified_deploy(root, standing(root), ["publish.py", "--deploy"],
                                           unpushed_fn=zero, uncommitted_fn=lambda r: 2, head_fn=h)
        check([kind(e) for e in standing(root)] == ["commit", "alignment", "other"],
              "nothing unpushed but close_print's paths dirty: push retires, COMMIT stays")
        check("HEAD abc1234567" in _read(paths(root)[1]), "HEAD is in the evidence")
        msg = retire_after_verified_deploy(root, standing(root), ["publish.py", "--deploy"],
                                           unpushed_fn=zero, uncommitted_fn=lambda r: None, head_fn=h)
        check([kind(e) for e in standing(root)] == ["commit", "alignment", "other"],
              "uncommitted count unknown: a commit alarm stays")
        msg = retire_after_verified_deploy(root, standing(root), ["publish.py", "--deploy"],
                                           unpushed_fn=zero, uncommitted_fn=zero, head_fn=h)
        check([kind(e) for e in standing(root)] == ["alignment", "other"] and "2 kept" in msg,
              "pushed AND clean: the commit alarm retires; alignment and other never do")
        make(root, two)
        msg = retire_after_verified_deploy(root, standing(root),
                                           ["publish.py", "--deploy", "--i-know-the-tree-is-dirty"],
                                           unpushed_fn=zero, uncommitted_fn=zero, head_fn=h)
        check(len(standing(root)) == 2 and "dirty-tree" in msg,
              "a --i-know-the-tree-is-dirty deploy retires nothing")
        msg = retire_after_verified_deploy(root, None, ["publish.py"], unpushed_fn=zero, head_fn=h)
        check(len(standing(root)) == 2 and "no pre-deploy snapshot" in msg,
              "no snapshot (it failed): nothing retired")
        make(root, S1 + "\n")
        snap = standing(root)
        open(paths(root)[0], "a", encoding="utf-8").write(HD + "\n")  # written DURING the deploy
        retire_after_verified_deploy(root, snap, ["publish.py"], unpushed_fn=zero, head_fn=h)
        check(standing(root) == [HD], "an alarm written during the deploy is not in the snapshot: it stays")
        make(root, PUSH + "\n")
        retire_after_verified_deploy(root, standing(root), ["p"], unpushed_fn=lambda r: None, head_fn=h)
        check(len(standing(root)) == 1, "unpushed count unknown (git failed): a push alarm stays")

    print("-- retire_after_live_verify() and retire_after_close_print()")
    with tempfile.TemporaryDirectory() as root:
        make(root, S1 + "\n" + HD + "\n" + S4 + "\n")
        msg = retire_after_live_verify(root, standing(root), head_fn=h)
        check(standing(root) == [S1, S4] and "1 HALF-DEPLOY" in msg,
              "--verify-live retires HALF-DEPLOY only (the remedy its own text names now works)")
        check(retire_after_live_verify(root, None, head_fn=h).endswith("nothing retired")
              and standing(root) == [S1, S4], "--verify-live with no snapshot retires nothing")
        make(root, S1 + "\n" + PUSH + "\n" + COMMIT + "\n" + S4 + "\n" + OTHER + "\n")
        snap = standing(root)
        open(paths(root)[0], "a", encoding="utf-8").write(HD + "\n")  # during the close print
        msg = retire_after_close_print(root, snap, head_fn=h)
        check(standing(root) == [HD] and "retired 5" in msg and "CLOSE PRINT OK" in _read(paths(root)[1]),
              "CLOSE PRINT OK retires every kind in its start snapshot, not what came after")

    print("-- manual_retire()")
    with tempfile.TemporaryDirectory() as root:
        make(root, two, computed="2026-09-26")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and "not after" in msg and "CLOSE PRINT OK" in msg and len(standing(root)) == 2,
              "RESUME computed the SAME day as the alarm: refused, naming the paths that do resolve it")
        make(root, two, computed="2026-09-25")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and len(standing(root)) == 2, "RESUME computed BEFORE the alarm: refused")
        late = "2026-09-28T01:00:00 HALF-DEPLOY: later"
        for order in ((S1, late), (late, S1)):
            make(root, "\n".join(order) + "\n", computed="2026-09-27")
            n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
            check(n is None and len(standing(root)) == 2,
                  f"alarms 26 and 28 Sep, RESUME 27 Sep ({'newest last' if order[1] == late else 'newest first'}): refused")
        make(root, S4 + "\n", computed="2026-09-26")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 1 and standing(root) == [], "an ALIGNMENT alarm: same-day RESUME is fine, ALIGNED now proves it")
        make(root, S4 + "\n", computed="2026-09-26")
        n, msg = manual_retire(ev, root, align=lambda r: (1, "MISALIGNED:\n !! x"),
                               unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and len(standing(root)) == 1, "an alignment alarm while MISALIGNED: refused")
        make(root, S4 + "\n" + S1 + "\n", computed="2026-09-26")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and len(standing(root)) == 2,
              "alignment + a same-day deploy alarm: the day gate still applies to the deploy one")
        for stub, what in (((1, "ALIGNED — local == GitHub"), "rc 1 with ALIGNED text"),
                           ((0, "MISALIGNED:\n  !! x"), "rc 0 with MISALIGNED text"),
                           ((0, ""), "rc 0 with no verdict text"),
                           ((1, "MISALIGNED:\n  !! main LIVE STALE"), "rc 1 MISALIGNED")):
            make(root, two, computed="2026-09-27")
            n, msg = manual_retire(ev, root, align=lambda r, s=stub: s, unpushed_fn=zero,
                                   uncommitted_fn=zero)
            check(n is None and len(standing(root)) == 2, f"alignment {what}: refused")
        make(root, two, computed="2026-09-27")
        n, _ = manual_retire("x" * 19, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and len(standing(root)) == 2, "evidence of 19 characters: refused")
        n, _ = manual_retire(" " * 30, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and len(standing(root)) == 2, "evidence of only spaces: refused")
        make(root, S1 + "\nCLOSE PRINT FAILED, orphan with no date\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 1 and standing(root) == [],
              "an undated line UNDER a dated one is its continuation, retired with it")
        make(root, "CLOSE PRINT FAILED, no date\n" + S1 + "\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and "no leading date" in msg and len(standing(root)) == 2,
              "an undated entry (mixed with dated ones) is refused")
        make(root, "CLOSE PRINT FAILED, see the log of 2026-09-20 for why\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and "no leading date" in msg and len(standing(root)) == 1,
              "a date in the MIDDLE of an undated entry does not date it: refused")
        make(root, two, computed="2026-09-27")
        n, msg = manual_retire("x" * 20, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 2 and standing(root) == [], "evidence of exactly 20 characters: accepted")
        make(root, two, computed=None)
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n is None and len(standing(root)) == 2, "no published RESUME: refused")
        for un, what in ((lambda r: 2, "2 unpushed"), (lambda r: None, "unpushed unknown")):
            make(root, S1 + "\n" + PUSH + "\n", computed="2026-09-27")
            n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=un, uncommitted_fn=zero)
            check(n is None and "push first" in msg and len(standing(root)) == 2,
                  f"a deploy + push alarm with {what}: refused")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 2 and standing(root) == [], "a push alarm once nothing is unpushed: retired")
        for dirty, what in ((lambda r: 3, "3 uncommitted"), (lambda r: None, "uncommitted unknown")):
            make(root, COMMIT + "\n", computed="2026-09-27")
            n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=dirty)
            check(n is None and "commit first" in msg and len(standing(root)) == 1,
                  f"a commit alarm with {what}: refused")
        make(root, None, computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 0 and main_rc(["retire", "--evidence", ev], root) == 0,
              "nothing standing: returns 0 (not a refusal) and the CLI exits 0")
        make(root, two, computed="2026-09-27")
        extra = "2026-09-29T10:00:00 HALF-DEPLOY: appended while alignment ran"

        def align_and_append(r):
            open(paths(r)[0], "a", encoding="utf-8").write(extra + "\n")
            return aligned(r)
        n, msg = manual_retire(ev, root, align=align_and_append, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 2 and standing(root) == [extra] and "left standing" in msg,
              "an alarm appended DURING the checks is not retired under their evidence")
        make(root, two, computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero, uncommitted_fn=zero)
        check(n == 2 and standing(root) == [] and "alignment_check ALIGNED" in _read(paths(root)[1]),
              "later RESUME + ALIGNED: retired, and the log records the checks")

    print(f"\n{'SELFTEST FAILED' if fails else 'SELFTEST PASSED'} ({len(fails)} failed)")
    return 1 if fails else 0


def main_rc(argv, root=ROOT):
    if not argv or argv[0] == "show":
        ents = standing_entries(root)
        print(f"{len(ents)} standing deploy alarm(s)")
        for e in ents:
            print(f"  [{kind(e)}] " + e.replace("\n", "\n      "))
        return 0
    if argv[0] == "retire":
        if "--evidence" not in argv or argv.index("--evidence") + 1 >= len(argv):
            print("usage: deploy_alarm.py retire --evidence \"what proves it resolved\"")
            return 2
        n, msg = manual_retire(argv[argv.index("--evidence") + 1], root=root)
        print(msg)
        return 1 if n is None else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    sys.exit(main_rc(sys.argv[1:]))
