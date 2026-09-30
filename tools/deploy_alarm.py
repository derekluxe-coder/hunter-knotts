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
(close_print used to embed raw git output with its newlines). An undated line
with nothing dated above it is an entry of its own, with no date.

KINDS, AND WHAT RESOLVES EACH. A live-verified deploy proves the current build
is on both sites - nothing about GitHub, and not the alignment check:
  deploy     HALF-DEPLOY; close print failed at step 1 (gates) or 3 (deploy)
             -> retired by publish.py after DEPLOYED AND LIVE VERIFIED
  git        close print failed at step 2 or 3b (commit / push)
             -> retired by that deploy ONLY if nothing is unpushed (HEAD is on
                origin/main)
  alignment  step 4, and anything unrecognised ("other")
             -> never automatically; only by the manual path
A deploy run with --i-know-the-tree-is-dirty retires nothing.

ONLY WHAT WAS CHECKED IS RETIRED. publish.py snapshots the standing entries
BEFORE the upload and the manual path snapshots them BEFORE its checks; an
entry appended afterwards is left standing. Retiring RENAMES the alarm file
first (on Windows this fails outright while a writer holds it open, with
nothing changed), so a writer appending mid-retire lands in a fresh alarm
file; entries are then MOVED to scratch/night/DEPLOY_ALARM.resolved.log with
the evidence - never deleted. standing() also reads a leftover
DEPLOY_ALARM.txt.retiring, so a crash at any point leaves every alarm visible
(at worst logged twice or shown twice, never lost).

  python tools/deploy_alarm.py show
  python tools/deploy_alarm.py retire --evidence "what proves it resolved"
      REFUSES unless: every entry is dated; the published RESUME was computed
      on a day strictly after the newest entry; nothing is unpushed when a git
      entry is among them; and alignment_check.py reads ALIGNED now.
  python tools/deploy_alarm.py --selftest
"""

import datetime as dt
import os
import re
import subprocess
import sys
from collections import Counter

os.environ["PYTHONUTF8"] = "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATED = re.compile(r"(\d{4}-\d{2}-\d{2})")
MIN_EVIDENCE = 20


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
    head = entry.splitlines()[0]
    if "HALF-DEPLOY" in head:
        return "deploy"
    m = re.search(r"CLOSE PRINT FAILED at step (\w+)", head)
    if m:
        return {"1": "deploy", "3": "deploy", "2": "git", "3b": "git",
                "4": "alignment"}.get(m.group(1), "other")
    return "other"


def standing_entries(root=ROOT):
    alarm, _, pend = paths(root)
    return entries_of(_read(pend)) + entries_of(_read(alarm))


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


def retire(evidence, root=ROOT, only=None, now=None):
    """Move entries to the resolved log. only=None moves every entry present;
    otherwise only entries in `only` (a snapshot, multiset). Returns (moved, kept)."""
    alarm, resolved, pend = paths(root)
    if only is not None and not only:
        return [], []
    # 0. a leftover from a crashed retire rejoins the alarm file first
    if os.path.exists(pend):
        left = _read(pend)
        if left.strip():
            with open(alarm, "a", encoding="utf-8") as f:
                f.write(left if left.endswith("\n") else left + "\n")
        os.remove(pend)
    if not os.path.exists(alarm):
        return [], []
    # 1. rename FIRST: later appends create a fresh alarm file
    os.replace(alarm, pend)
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
    back = [e for e in kept] + entries_of(extra)
    if back:
        with open(alarm, "a", encoding="utf-8") as f:
            for e in back:
                f.write(e + "\n")
    os.remove(pend)
    return moved, back


def _unpushed(root=ROOT):
    try:
        p = subprocess.run(["git", "rev-list", "--count", "origin/main..HEAD"], cwd=root,
                           capture_output=True, text=True, timeout=30)
        return int(p.stdout.strip()) if p.returncode == 0 else None
    except Exception:
        return None


def _head(root=ROOT):
    try:
        p = subprocess.run(["git", "rev-parse", "--short=10", "HEAD"], cwd=root,
                           capture_output=True, text=True, timeout=30)
        return p.stdout.strip() if p.returncode == 0 else "?"
    except Exception:
        return "?"


def retire_after_verified_deploy(root, snapshot, argv, unpushed_fn=_unpushed, head_fn=_head,
                                 now=None):
    """publish.py calls this after DEPLOYED AND LIVE VERIFIED. Returns a line to print."""
    if snapshot is None:
        return "  deploy alarms: no pre-deploy snapshot - nothing retired"
    if not snapshot:
        return ""
    if "--i-know-the-tree-is-dirty" in argv:
        return (f"  deploy alarms: {len(snapshot)} kept - a dirty-tree deploy proves "
                "nothing about git")
    n_unpushed = unpushed_fn(root)
    proven = [e for e in snapshot
              if kind(e) == "deploy" or (kind(e) == "git" and n_unpushed == 0)]
    if not proven:
        return (f"  deploy alarms: {len(snapshot)} standing, none of a kind this deploy "
                "resolves - kept")
    moved, _ = retire(f"publish.py --deploy: both sites deployed and live-verified at HEAD "
                      f"{head_fn(root)}; unpushed={n_unpushed}", root=root, only=proven, now=now)
    left = len(snapshot) - len(moved)
    return (f"  retired {len(moved)} deploy alarm(s) -> scratch/night/DEPLOY_ALARM.resolved.log"
            + (f"; {left} kept (not a kind this deploy proves)" if left else ""))


def _resume_computed(root=ROOT):
    text = _read(os.path.join(root, "deploy", "main", "record", "RESUME.md"))
    m = re.search(r"Computed\s+(\d{4}-\d{2}-\d{2})", text)
    return dt.date.fromisoformat(m.group(1)) if m else None


def _alignment(root=ROOT):
    p = subprocess.run([sys.executable, os.path.join(root, "tools", "alignment_check.py")],
                       cwd=root, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def manual_retire(evidence, root=ROOT, align=_alignment, unpushed_fn=_unpushed, now=None):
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
    computed = _resume_computed(root)
    if computed is None:
        return None, "REFUSED: deploy/main/record/RESUME.md carries no Computed date"
    if computed <= max(dates):
        return None, (f"REFUSED: the published RESUME was computed {computed}, not after "
                      f"the newest alarm ({max(dates)}); only a later live-verified deploy "
                      "resolves it (the next one retires deploy-kind alarms by itself)")
    if any(kind(e) == "git" for e in snap):
        n = unpushed_fn(root)
        if n != 0:
            return None, (f"REFUSED: a commit/push alarm stands and {n} commit(s) are not "
                          "on origin/main - push first")
    rc, out = align(root)
    if rc != 0 or "ALIGNED" not in out or "MISALIGNED" in out:
        return None, "REFUSED: alignment_check.py does not read ALIGNED now:\n" + out[-800:]
    moved, kept = retire(f"{ev} | checked: alignment_check ALIGNED; published RESUME "
                         f"computed {computed}, after the newest alarm {max(dates)}",
                         root=root, only=snap, now=now)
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
        for f in (a, p):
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
    S1 = "2026-09-26T06:46:52 CLOSE PRINT FAILED at step 1 (gates/build): see close_print.log"
    HD = "2026-09-26T07:00:00 HALF-DEPLOY: main deployed, the other FAILED"
    PUSH = ("2026-09-26T08:00:00 CLOSE PRINT FAILED at step 2 (push): To github.com:x.git\n"
            " ! [rejected]        main -> main (non-fast-forward)\n"
            "hint: Updates were rejected because the tip of your current branch is behind")
    S4 = "2026-09-26T09:00:00 CLOSE PRINT FAILED at step 4 (alignment): printers disagree"
    two = S1 + "\n\n" + HD + "\n"
    ev = "publish.py --deploy: both sites deployed and live-verified"

    print("-- entries and kinds")
    ents = entries_of(S1 + "\n" + PUSH + "\n" + S4 + "\n")
    check(len(ents) == 3 and ents[1].count("\n") == 2,
          "a multi-line git alarm is ONE entry (its undated lines are continuations)")
    check([kind(e) for e in ents] == ["deploy", "git", "alignment"]
          and kind(HD) == "deploy" and kind("2026-09-26 CLOSE PRINT FAILED at step 3b (push): x") == "git"
          and kind("2026-09-26 CLOSE PRINT FAILED at step 3 (deploy/verify)") == "deploy"
          and kind("2026-09-26 something new") == "other",
          "kinds: step1/3/HALF-DEPLOY deploy, step2/3b git, step4 alignment, unknown other")
    check(entries_of("orphan one\norphan two\n" + S1 + "\n") == ["orphan one\norphan two", S1],
          "undated lines above any dated line form one undated entry")
    check(newest([S4, S1, "undated"]) == S4 and newest([S1, PUSH]).startswith(PUSH[:19]),
          "newest() picks the latest DATED entry, never a continuation line")

    print("-- retire()")
    with tempfile.TemporaryDirectory() as root:
        alarm, resolved, pend = paths(root)
        make(root)
        check(retire(ev, root) == ([], []) and not os.path.exists(resolved),
              "no alarm file: retires nothing and writes no log")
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

        def race(a, p):
            open(a, "a", encoding="utf-8").write(late_new + "\n")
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
        g["_after_rename"], g["_read"] = race, racing_read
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
        os.replace(alarm, pend)  # as if a retire died right after its rename
        check(standing(root) == [S1, HD], "a leftover .retiring file is still counted as standing")
        moved, _ = retire(ev, root)
        check(len(moved) == 2 and not os.path.exists(pend), "the next retire absorbs a leftover")
        make(root, two)
        log_before = _read(resolved)
        real_replace = os.replace
        os.replace = lambda a, b: (_ for _ in ()).throw(PermissionError("writer holds the file"))
        try:
            try:
                retire(ev, root)
                ok = False
            except PermissionError:
                ok = True
        finally:
            os.replace = real_replace
        check(ok and standing(root) == [S1, HD] and _read(resolved) == log_before,
              "a refused rename (file held open) changes nothing and logs nothing")

    print("-- retire_after_verified_deploy()")
    with tempfile.TemporaryDirectory() as root:
        h = lambda r: "abc1234567"
        make(root, S1 + "\n" + HD + "\n" + PUSH + "\n" + S4 + "\n")
        snap = standing(root)
        msg = retire_after_verified_deploy(root, snap, ["publish.py", "--deploy"],
                                           unpushed_fn=lambda r: 3, head_fn=h)
        check([kind(e) for e in standing(root)] == ["git", "alignment"] and "2 kept" in msg,
              "unpushed commits: deploy kinds retire, the push and alignment alarms stay")
        msg = retire_after_verified_deploy(root, standing(root), ["publish.py", "--deploy"],
                                           unpushed_fn=zero, head_fn=h)
        check([kind(e) for e in standing(root)] == ["alignment"] and "HEAD abc1234567" in _read(paths(root)[1]),
              "nothing unpushed: the push alarm retires too, HEAD is in the evidence; alignment stays")
        msg = retire_after_verified_deploy(root, standing(root), ["publish.py", "--deploy"],
                                           unpushed_fn=zero, head_fn=h)
        check([kind(e) for e in standing(root)] == ["alignment"] and "resolves - kept" in msg,
              "an alignment/other alarm is never retired by a deploy")
        make(root, two)
        msg = retire_after_verified_deploy(root, standing(root),
                                           ["publish.py", "--deploy", "--i-know-the-tree-is-dirty"],
                                           unpushed_fn=zero, head_fn=h)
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

    print("-- manual_retire()")
    with tempfile.TemporaryDirectory() as root:
        make(root, two, computed="2026-09-26")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n is None and "not after" in msg and len(standing(root)) == 2,
              "RESUME computed the SAME day as the alarm: refused")
        make(root, two, computed="2026-09-25")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n is None and len(standing(root)) == 2, "RESUME computed BEFORE the alarm: refused")
        late = "2026-09-28T01:00:00 HALF-DEPLOY: later"
        for order in ((S1, late), (late, S1)):
            make(root, "\n".join(order) + "\n", computed="2026-09-27")
            n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
            check(n is None and len(standing(root)) == 2,
                  f"alarms 26 and 28 Sep, RESUME 27 Sep ({'newest last' if order[1] == late else 'newest first'}): refused")
        for stub, what in (((1, "ALIGNED — local == GitHub"), "rc 1 with ALIGNED text"),
                           ((0, "MISALIGNED:\n  !! x"), "rc 0 with MISALIGNED text"),
                           ((0, ""), "rc 0 with no verdict text"),
                           ((1, "MISALIGNED:\n  !! main LIVE STALE"), "rc 1 MISALIGNED")):
            make(root, two, computed="2026-09-27")
            n, msg = manual_retire(ev, root, align=lambda r, s=stub: s, unpushed_fn=zero)
            check(n is None and len(standing(root)) == 2, f"alignment {what}: refused")
        make(root, two, computed="2026-09-27")
        n, _ = manual_retire("x" * 19, root, align=aligned, unpushed_fn=zero)
        check(n is None and len(standing(root)) == 2, "evidence of 19 characters: refused")
        n, _ = manual_retire(" " * 30, root, align=aligned, unpushed_fn=zero)
        check(n is None and len(standing(root)) == 2, "evidence of only spaces: refused")
        make(root, S1 + "\nCLOSE PRINT FAILED, orphan with no date\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n == 1 and standing(root) == [],
              "an undated line UNDER a dated one is its continuation, retired with it")
        make(root, "CLOSE PRINT FAILED, no date\n" + S1 + "\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n is None and "no leading date" in msg and len(standing(root)) == 2,
              "an undated entry (mixed with dated ones) is refused")
        make(root, "CLOSE PRINT FAILED, see the log of 2026-09-20 for why\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n is None and "no leading date" in msg and len(standing(root)) == 1,
              "a date in the MIDDLE of an undated entry does not date it: refused")
        make(root, two, computed="2026-09-27")
        n, msg = manual_retire("x" * 20, root, align=aligned, unpushed_fn=zero)
        check(n == 2 and standing(root) == [], "evidence of exactly 20 characters: accepted")
        make(root, two, computed=None)
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n is None and len(standing(root)) == 2, "no published RESUME: refused")
        make(root, PUSH + "\n", computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=lambda r: 2)
        check(n is None and "push first" in msg and len(standing(root)) == 1,
              "a push alarm with commits still unpushed: refused")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n == 1 and standing(root) == [], "a push alarm once nothing is unpushed: retired")
        make(root, None, computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n == 0 and main_rc(["retire", "--evidence", ev], root) == 0,
              "nothing standing: returns 0 (not a refusal) and the CLI exits 0")
        make(root, two, computed="2026-09-27")
        extra = "2026-09-29T10:00:00 HALF-DEPLOY: appended while alignment ran"

        def align_and_append(r):
            open(paths(r)[0], "a", encoding="utf-8").write(extra + "\n")
            return aligned(r)
        n, msg = manual_retire(ev, root, align=align_and_append, unpushed_fn=zero)
        check(n == 2 and standing(root) == [extra] and "left standing" in msg,
              "an alarm appended DURING the checks is not retired under their evidence")
        make(root, two, computed="2026-09-27")
        n, msg = manual_retire(ev, root, align=aligned, unpushed_fn=zero)
        check(n == 2 and standing(root) == [] and "alignment_check ALIGNED" in _read(paths(root)[1]),
              "later RESUME + ALIGNED: retired, and the log records both checks")

    print(f"\n{'SELFTEST FAILED: ' + str(len(fails)) if fails else 'SELFTEST PASSED'} ({len(fails)} failed)")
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
