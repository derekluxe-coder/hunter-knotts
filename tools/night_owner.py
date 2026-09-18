#!/usr/bin/env python3
"""night_owner.py — ONE session on the record at a time (5 Sep 2026).

Two Claude sessions and a retired ZCode timer were found working the same repo on the
afternoon of 5 Sep. The one-writer rule was prose. This makes the observable half of
it a command every session runs before it touches record/, before it schedules a night
run, and at 1 AM before a night run starts:

    python tools/night_owner.py            # exit 0 = QUIET (no other session active), exit 1 = ACTIVE
    python tools/night_owner.py --minutes 45
    python tools/night_owner.py --ignore job_068_probe,job_069_integrate   # my own earlier jobs
    python tools/night_owner.py --close    # LAST act of a session: declare the hand-off

--close, and why it is not a way around the gate
------------------------------------------------
A session that did real work leaves record/ files minutes old, and this check
cannot tell "another session is editing right now" from "the previous session
finished four minutes ago". So every productive session marked ITSELF ACTIVE and
told the next one to stop and touch nothing — a defect recorded three times
(22.13(4), 22.20(1), 22.22(6)) and never fixed, which on 17 Sep made the owner's
own hand-off confusing enough that he had to ask what to do about it.

--close writes out/session_closed.marker. When that marker is NEWER than the
newest record/ touch, the touch belongs to a session that has already declared
itself finished, so this is a hand-off and the check proceeds with a NOTE saying
so. It cannot be used to silence a real collision: a crashed or still-running
session never reaches its last act, so it still reports ACTIVE; and a session
that wrote the marker and then kept editing makes its own record/ touch newer
than the marker, which fires the gate again. The check is self-correcting.
Write it LAST. It is a statement about the past, not a reservation.

ACTIVE means: out/runner.log shows a job started within the window, or out/jobs/running/ holds
an executing .cmd, or a .cmd is queued and unexecuted, or a reading-engine run folder was
created within the window (ZCode's 8 AM / 2 PM firings showed up only there). A session
that sees ACTIVE does not edit record/, run the runner, or touch Chrome; it says so and
waits. The scheduling half (do not create a second night trigger) lives in the reminder
text and NEXT_SESSION section 0 and cannot be checked from the repo; that is recorded as
UNENFORCED in record/rules.json.
"""
import argparse, datetime as dt, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKER = os.path.join(ROOT, "out", "session_closed.marker")


def close_session(now):
    """Declare the hand-off — but only if the session really is finished.

    THE MARKER HAS TO MEAN SOMETHING OR IT IS WORSE THAN NOTHING. Writing it
    over a record/ tree with uncommitted changes is a false statement: it tells
    the next session "my touches are history, go ahead" while unbanked edits sit
    in the working tree, which is the same shape as the never-list rule against
    deploying from an uncommitted tree. So --close refuses on a dirty record/
    and names the files.

    If git itself cannot be consulted, it writes anyway and SAYS it could not
    check. Refusing on a git hiccup would strand the owner in exactly the
    confusion this flag exists to remove, and the next session re-runs
    integrity.py and publish.py over the tree regardless.
    """
    dirty = None
    try:
        r = subprocess.run(["git", "status", "--porcelain", "--", "record"],
                           cwd=ROOT, capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            dirty = (r.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        dirty = None
    if dirty:
        print("NIGHT OWNER --close: REFUSED — record/ has uncommitted changes, so this "
              "session is not finished:")
        for line in dirty.splitlines()[:8]:
            print("   " + line)
        print("   -> commit with explicit paths (never `git add -A`), gate with publish.py, "
              "then run --close again.")
        return 1
    stamp = now.isoformat(timespec="seconds")
    try:
        os.makedirs(os.path.dirname(MARKER), exist_ok=True)
        with open(MARKER, "w", encoding="utf-8") as fh:
            fh.write(
                f"session closed cleanly at {stamp}\n"
                "record/ committed; written as the session's LAST act.\n"
                "If any record/ file is newer than this marker, that session did NOT\n"
                "hand off cleanly and night_owner.py will correctly report ACTIVE.\n")
    except OSError as e:
        print(f"NIGHT OWNER --close: could not write {MARKER}: {e}")
        return 1
    if dirty is None:
        print("NIGHT OWNER --close: WARNING — could not run git, so the record/ tree was "
              "NOT verified clean. Marker written anyway; check the tree by hand.")
    print(f"NIGHT OWNER: CLOSED — {os.path.relpath(MARKER, ROOT)} written at {stamp}. "
          "The next session will read this session's record/ touches as a hand-off and "
          "start immediately, with no 45-minute wait.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=int, default=45)
    ap.add_argument("--ignore", default="", help="comma-separated names that are THIS session's own: runner job names and engine target ids "
                                                 "(e.g. job_068_probe,m157-age-days); they do not count as another session. Naming them is the audit trail.")
    ap.add_argument("--close", action="store_true",
                    help="LAST act of a session: write out/session_closed.marker so the next session "
                         "reads this session's record/ touches as a hand-off instead of a collision. "
                         "See the module docstring for why this cannot hide a real second writer.")
    a = ap.parse_args()
    now = dt.datetime.now()
    if a.close:
        return close_session(now)
    window = dt.timedelta(minutes=a.minutes)
    signs = []
    # When this runs INSIDE a runner job, that job is us, not another session: out/runner.ps1
    # exports JOB=<path of the executing .cmd>; ignore that one job everywhere below.
    self_job = os.path.splitext(os.path.basename(os.environ.get("JOB", "")))[0]
    own = {x.strip() for x in a.ignore.split(",") if x.strip()} | ({self_job} if self_job else set())
    rl = os.path.join(ROOT, "out", "runner.log")
    if os.path.exists(rl):
        lines = open(rl, encoding="utf-8", errors="replace").read().strip().splitlines()
        for ln in lines[-40:]:
            m = re.match(r"\[(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\]\s+running\s+(\S+)", ln)
            if m:
                if m.group(2) in own:
                    continue
                t = dt.datetime.fromisoformat(m.group(1))
                if now - t <= window:
                    signs.append(f"runner job {m.group(2)} started {m.group(1)}")
    jobs = os.path.join(ROOT, "out", "jobs")
    if os.path.isdir(jobs):
        # out/runner.ps1 keeps a permanent out/jobs/running/ DIRECTORY and moves the executing
        # .cmd into it; the directory's existence means nothing, a .cmd inside it means a job
        # is executing right now (5 Sep 2026: the first version of this check read the bare
        # directory as ACTIVE and would have blocked every session forever).
        running = os.path.join(jobs, "running")
        if os.path.isfile(running):
            signs.append("out/jobs/running marker file present (a job is executing)")
        elif os.path.isdir(running):
            executing = [f for f in os.listdir(running) if f.endswith(".cmd") and os.path.splitext(f)[0] not in own]
            if executing:
                signs.append(f"job executing now: {executing[:3]}")
        queued = [f for f in os.listdir(jobs) if f.endswith(".cmd")]
        if queued:
            signs.append(f"queued unexecuted job(s): {queued[:5]}")
    eng = os.path.join(ROOT, "scratch", "vision_test", "engine")
    if os.path.isdir(eng):
        for d in os.listdir(eng):
            if any(d == x or d.startswith(x + "__") for x in own):
                continue   # this session's own engine runs (named in --ignore by target id)
            m = re.search(r"__(\d{8}_\d{6})$", d)
            if m:
                try:
                    t = dt.datetime.strptime(m.group(1), "%Y%m%d_%H%M%S")
                except ValueError:
                    continue
                if now - t <= window:
                    signs.append(f"engine run folder {d} created {m.group(1)}")
    # 12 Sep (Derek's 22.7 item 1, owed since 10 Sep): the engine-run signal
    # ages out while a long session is mid-publish and the check says QUIET.
    # Two CLI-native signals close that hole: uncommitted record/ changes, and
    # a fresh mtime on any record/ DATA file (derived ledgers excluded — any
    # lane regenerates those).
    # 17 Sep 2026: the publish/build OUTPUTS are now excluded too, which 22.20(1)
    # asked for and which this session needed twice in one night. publish.py
    # regenerates every one of these on EVERY run in EVERY lane, so a fresh
    # mtime on them says nothing whatever about another session editing record
    # DATA -- it only says somebody ran the pipeline, which is the thing every
    # session is told to do. Left unexcluded, any session that publishes marks
    # ITSELF ACTIVE for the next 45 minutes and then cannot make its own next
    # record write; that is a false positive that has now cost three sessions.
    # NOTHING THAT CARRIES A CLAIM IS EXCLUDED: persons, events, sources,
    # conflicts, identities, readings, negatives, reviews, policy, veins,
    # priorities and routes_log.jsonl all stay watched, so a second session
    # editing the record still trips this check immediately. routes_log.jsonl in
    # particular is deliberately NOT excluded -- a fresh route IS another
    # session working, and it correctly caught this one.
    DERIVED = {"verification_ledger.json", "work_ledger.json",
               "queue_ledger.json", ".last_scorecard.json", ".tool_hashes.json",
               # publish.py / build.py regenerated artifacts:
               "completion.json", "deploy_manifest.json", "persons_joined.json",
               "idmap.json", "VALIDATION.txt", "hunter-knotts.ged"}
    rec = os.path.join(ROOT, "record")
    newest = None
    newest_file = None          # THE FILE THAT ACTUALLY TRIPPED THE TEST
    dirty = []
    for f in os.listdir(rec):
        p = os.path.join(rec, f)
        if not os.path.isfile(p) or f in DERIVED:
            continue
        try:
            mtime = dt.datetime.fromtimestamp(os.path.getmtime(p))
        except OSError:
            continue
        if newest is None or mtime > newest:
            newest = mtime
            newest_file = f
        if f.endswith((".json", ".jsonl")):
            dirty.append(f)
    if newest is not None and now - newest <= window:
        # 17 Sep 2026: this line used to recompute max(mtime) over ALL of
        # record/ INCLUDING the derived files the test had just excluded, so the
        # name it printed was frequently NOT the file that tripped the check.
        # It sent 22.13's session hunting .tool_hashes.json when the real
        # trigger was deploy_manifest.json, and it sent THIS session hunting
        # completion.json when the real trigger was sources.json. A check whose
        # stated cause differs from its real one is worse than a silent one:
        # it spends the next session's first twenty minutes on the wrong
        # evidence. Both 22.13(4) and 22.20(1) recorded it as "worth fixing,
        # not fixed"; it is fixed now, and it reports the file the TEST chose.
        # 17 Sep 2026 — A CLEAN HANDOFF IS NOT A SECOND WRITER.
        # This test cannot tell "another session is editing right now" from
        # "the previous session finished four minutes ago", so every session
        # that did real work marked ITSELF ACTIVE for the next 45 minutes and
        # the following session was told to stop and touch nothing. Recorded as
        # a defect three times (22.13(4), 22.20(1), 22.22(6)) and never fixed;
        # today it made the owner's own hand-off confusing enough that he had to
        # ask what to do about it.
        # A session now writes out/session_closed.marker as its LAST act. If
        # that marker is NEWER than the newest record/ touch, the touch belongs
        # to a session that has already declared itself finished, and this is a
        # handoff rather than a collision.
        # THIS DOES NOT WEAKEN THE GATE, and the reason matters: a crashed or
        # still-running session never writes the marker, so it still reports
        # ACTIVE; and if a session wrote the marker and then kept editing, its
        # new record/ touch would be newer than the marker and the gate would
        # fire again. The check is self-correcting.
        # ONE constant, read here and written by --close/close_session(). These
        # were two separate string literals for about ten minutes; if they ever
        # drift the reader silently stops finding the writer's file and the gate
        # goes back to blocking every hand-off with no visible cause.
        handed_off = False
        try:
            if os.path.isfile(MARKER):
                cm = dt.datetime.fromtimestamp(os.path.getmtime(MARKER))
                handed_off = cm >= newest
        except OSError:
            handed_off = False
        if handed_off:
            print(f"NOTE: record/{newest_file} was touched "
                  f"{int((now-newest).total_seconds()//60)} min ago, but "
                  f"out/session_closed.marker is newer — the previous session "
                  f"declared itself finished, so this is a HANDOFF and not a "
                  f"second writer. Proceeding.")
        else:
            signs.append(f"record/ data file touched {int((now-newest).total_seconds()//60)} min ago "
                         f"(newest non-derived: {newest_file})")
    # 14 Sep: a headless night shift that has not yet touched record/ is
    # invisible to every signal above, so a second scheduler firing at the
    # same minute could pass QUIET beside it. night_run.bat writes this marker
    # at start and removes it at exit; the shift's own processes inherit
    # HK_NIGHT_SHIFT=1 and skip the marker (it is theirs).
    marker = os.path.join(ROOT, "out", "night_running.marker")
    if os.path.isfile(marker) and not os.environ.get("HK_NIGHT_SHIFT"):
        try:
            age = now - dt.datetime.fromtimestamp(os.path.getmtime(marker))
            if age <= dt.timedelta(hours=8):
                signs.append(f"night shift running (out/night_running.marker, {int(age.total_seconds()//60)} min old)")
        except OSError:
            pass
    if signs:
        print(f"NIGHT OWNER: ACTIVE — another session appears to be working the record (window {a.minutes} min):")
        for s in signs[:8]:
            print("   - " + s)
        print("   -> do not edit record/, do not drop runner jobs, do not touch Chrome or the research browser. Wait or hand off.")
        return 1
    print(f"NIGHT OWNER: QUIET — no runner job, marker, queued job or engine run in the last {a.minutes} min. Clear to work.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
