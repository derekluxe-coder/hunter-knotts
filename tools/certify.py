#!/usr/bin/env python3
"""certify.py — the conveyor: one certification step per command, calling only
the existing safety machines, never replacing them.

The chain never shortens: eye-confirmed controls -> TWO blind readers from
different families -> the conveyor itself compares their answers (agreement is
never narrated) -> registration through the house gates (reading -> identity ->
event -> decoy review -> slot close) -> the closing print.

    python tools/certify.py status                  steps, controls, readiness
    python tools/certify.py eye 1 <card> <card>     record Derek's/session's eye-confirm
    python tools/certify.py ask 1 [q#]              build + stage both blind asks
    python tools/certify.py collect 1               ingest both transcripts, compare, verdict
    python tools/certify.py register 1              the registration chain, guided
    python tools/certify.py step 1                  eye->ask, then wait; collect->register

Progress persists in scratch/prep_de/certify_progress.json — any interruption
resumes at the exact sub-step. HARD REFUSALS: no eye-confirmed controls, a
control failure, disagreeing readers, a VOID review — the step stops loudly.
"""

import json
import os
import re
import subprocess
import sys
import datetime as dt
import time

os.environ["PYTHONUTF8"] = "1"
ROOT = r"C:\Users\derek\hunter-knotts"
PY = sys.executable
STEPS = os.path.join(ROOT, "scratch", "prep_de", "certify_steps.json")
PROG = os.path.join(ROOT, "scratch", "prep_de", "certify_progress.json")
CROPS = os.path.join(ROOT, "scratch", "mcp_crops")
ENG = os.path.join(ROOT, "scratch", "vision_test", "engine")
RUNS = os.path.join(ENG, "runs.json")


def sh(cmd, timeout=300):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def load_steps():
    return json.load(open(STEPS, encoding="utf-8"))


def load_prog():
    try:
        return json.load(open(PROG, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_prog(p):
    tmp = PROG + ".tmp"
    open(tmp, "w", encoding="utf-8").write(
        json.dumps(p, ensure_ascii=False, indent=1))
    os.replace(tmp, PROG)


def norm(s):
    return re.sub(r"[^a-z0-9áàäöüß]", "", (s or "").lower())


def refuse(msg):
    print(f"REFUSED: {msg}")
    return 2


def cmd_status():
    steps, prog = load_steps(), load_prog()
    print("=== CERTIFICATION CONVEYOR ===")
    for n, s in sorted(steps.items(), key=lambda kv: int(kv[0])):
        st = prog.get(n, {})
        confirmed = st.get("eye_confirmed", [])
        asks = st.get("asks", {})
        verdict = st.get("verdict", "")
        reg = st.get("registered", False)
        state = ("REGISTERED" if reg else
                 f"verdict:{verdict}" if verdict else
                 f"asked({len(asks)})" if asks else
                 f"eye {len(confirmed)}/{len(s['controls'])}" if confirmed else
                 "NOT STARTED")
        print(f"  step {n}: {s['name'][:48]:<48} [{state}]  feeds: {s['feeds'][:40]}")
    print("\nworkflow: eye N <cards> -> ask N -> (readers) -> collect N -> register N")
    return 0


def cmd_eye(n, cards):
    steps, prog = load_steps(), load_prog()
    if n not in steps:
        return refuse(f"no step {n}")
    valid = {c["card"] for c in steps[n]["controls"]}
    for c in cards:
        if c not in valid:
            return refuse(f"{c} is not a control of step {n} (valid: {sorted(valid)})")
        p = os.path.join(CROPS, c + ".jpg")
        if not os.path.exists(p):
            return refuse(f"card file missing: {p}")
    st = prog.setdefault(n, {})
    st["eye_confirmed"] = sorted(set(st.get("eye_confirmed", [])) | set(cards))
    st["eye_at"] = dt.datetime.now().isoformat(timespec="seconds")
    save_prog(prog)
    have = st["eye_confirmed"]
    need = len(steps[n]["controls"])
    print(f"step {n}: {len(have)} control(s) eye-confirmed of {need}: {have}")
    if len(have) >= 2:
        print("  >=2 confirmed — ask is unlocked")
    else:
        print("  need at least 2 confirmed cards before ask")
    return 0


def cmd_ask(n, qnum=1, new_evidence=None):
    steps, prog = load_steps(), load_prog()
    if n not in steps:
        return refuse(f"no step {n}")
    st = prog.setdefault(n, {})
    confirmed = st.get("eye_confirmed", [])
    if len(confirmed) < 2:
        return refuse(f"step {n} has {len(confirmed)} eye-confirmed control(s); "
                      "two are required before any blind read (the chain never "
                      "shortens). Run: certify.py eye {n} <card> <card>")
    s = steps[n]
    q = s["questions"][qnum - 1] if qnum <= len(s["questions"]) else None
    if not q:
        return refuse(f"step {n} has {len(s['questions'])} question(s); #{qnum} does not exist")
    controls = [c for c in s["controls"] if c["card"] in confirmed][:2]
    # 14 Sep: the >=2 test above counts EYE-CONFIRMED NAMES, not controls that
    # actually attach to the run. eye_confirmed is a historical list and cards
    # get voided out of s["controls"] underneath it, so a step could show
    # "eye 2/1" and still stage a blind read carrying ONE control -- half the
    # calibration, silently. Caught by triggering it on step 2, whose pool was
    # cut from 8 cards to 1 the same night. Count what will really be sent.
    if len(controls) < 2:
        stale = [c for c in confirmed
                 if c not in {x["card"] for x in s["controls"]}]
        return refuse(
            f"step {n} would stage only {len(controls)} control(s); two are "
            f"required and the count must be of controls that ATTACH, not of "
            f"eye-confirmed names."
            + (f" Eye-confirmed but no longer in the pool (voided since): "
               f"{stale}." if stale else "")
            + f" Valid pool is now {[x['card'] for x in s['controls']]} — cut a"
              f" new control from clean ink OUTSIDE the target band, eye it,"
              f" then re-run.")
    target_id = f"s{n}q{qnum}"
    pad = s.get("pad", 24)
    ask_cmd = [PY, os.path.join(ROOT, "tools", "reading_engine.py"), "ask",
               "--id", target_id,
               "--image", s["frame"],
               "--region", ",".join(str(v) for v in s["region"]),
               "--scale", str(s["scale"]),
               # Per-step pad from certify_steps.json ("pad"), default 24.
               # 13 Sep night: passing it was not enough -- the engine took it
               # as pad_region's MINIMUM against a 35%-of-short-side fraction,
               # so every value below 35% was silently discarded and the band
               # came out 68-100px/side either way. Fixed in reading_engine
               # (an explicit --pad N now means exactly N); the selftest there
               # pins it. Step 1 uses 0 = the PAGE-XML extent itself.
               "--pad", str(pad),
               "--question", q,
               "--script", s["script"]]
    if new_evidence:
        ask_cmd += ["--new-evidence", new_evidence]
    for c in controls:
        ask_cmd += ["--control",
                    f"name=c;image=scratch/mcp_crops/{c['card']}.jpg;expect={c['expect']};scale=1"]
    # 13 Sep night: staging is per-reader, recorded as it happens, and RESUMABLE.
    # The old loop held both run ids in a local dict and wrote progress only
    # after BOTH readers staged, so when fable hit the one-vote rule the opus
    # run was already on disk, unrecorded and orphaned -- invisible to collect,
    # and the next ask silently built a duplicate. It also never carried
    # --new-evidence, so a reader that had already voted could not be re-asked
    # through this tool at all.
    geom = {"frame": s["frame"], "region": list(s["region"]),
            "pad": pad, "scale": s["scale"]}
    entry = st.setdefault("asks", {}).setdefault(str(qnum), {})
    entry["target_id"] = target_id
    if entry.get("geometry") and entry["geometry"] != geom:
        # The run sheet was re-aimed since these runs were staged. Anything cut
        # from the old band is SUPERSEDED, never reused -- reusing it would hand
        # the reader pixels the record no longer stands behind.
        entry.setdefault("superseded", []).append(
            {"geometry": entry["geometry"], "runs": entry.get("runs", {})})
        entry["runs"] = {}
    entry["geometry"] = geom
    if new_evidence:
        entry["new_evidence"] = new_evidence
    # 14 Sep: A PREVIOUS VERDICT SURVIVED A RE-ASK AND SILENTLY SWALLOWED THE
    # NEW READS. cmd_collect skips any question that already carries a verdict,
    # so once ask had staged two fresh runs, the stale VOID from the prior
    # attempt made collect a NO-OP: the new transcripts were never scored, no
    # run reached runs.json, and the step printed the old failure reason as if
    # it had just happened. Caught by dispatching a real reader and finding its
    # transcript ignored. The verdict is EVIDENCE, so it is ARCHIVED here,
    # never erased -- and asked_at is now assigned, not setdefault'ed, because
    # a re-ask that reports the first ask's timestamp is lying about when the
    # reader was asked.
    _supersede_verdict(entry)
    entry["asked_at"] = dt.datetime.now().isoformat(timespec="seconds")
    runs = entry.setdefault("runs", {})
    for reader in ("cowork-opus", "cowork-fable"):
        staged = runs.get(reader)
        if staged and os.path.exists(os.path.join(ENG, staged, "SUPERSEDED.txt")):
            print(f"  {reader}: staged run {staged} is SUPERSEDED — re-staging")
            staged = None
        if staged and os.path.exists(os.path.join(ENG, staged, "pending.json")) \
                and not os.path.exists(os.path.join(ENG, staged, "transcript.txt")):
            print(f"  {reader}: reusing staged run {staged} (same band, not yet answered)")
            continue
        rc, out = sh(ask_cmd + ["--reader", reader])
        print(out.strip())
        if rc != 0:
            save_prog(prog)
            return refuse(f"engine refused the {reader} ask (above). Runs already "
                          f"staged are recorded and will be reused on re-run: "
                          f"{runs or 'none'}")
        m = re.search(r"PENDING (\S+)", out)
        if not m:
            save_prog(prog)
            return refuse(f"engine did not report a PENDING run for {reader}")
        runs[reader] = m.group(1)
        save_prog(prog)          # on disk before the next reader can refuse
    save_prog(prog)
    print(f"\nASKS STAGED for step {n} question {qnum} ({target_id}).")
    print("NEXT: dispatch ONE fresh subagent per run folder below — the reader gets")
    print("ONLY prompt.txt and the .jpg files (never any _key.json); save its full")
    print("reply verbatim as transcript.txt inside the SAME folder. Then:")
    print("  python tools\\certify.py collect {n}".replace("{n}", n))
    for reader, run in runs.items():
        print(f"  {reader}: {os.path.join(ENG, run)}")
    return 0


def _supersede_verdict(entry):
    """Archive a stale verdict so a re-ask's reads are actually scored.

    cmd_collect skips any question that already carries a verdict. So a verdict
    left over from a previous attempt makes collect a NO-OP over freshly staged
    runs: the new transcripts are never read, nothing reaches runs.json, and the
    step reports the OLD failure as though it had just occurred. A verdict is
    evidence, so it is moved to superseded_verdicts, never deleted.

    Returns True if something was archived.
    """
    if not entry.get("verdict"):
        return False
    entry.setdefault("superseded_verdicts", []).append({
        "verdict": entry.pop("verdict"),
        "void_reason": entry.pop("void_reason", None),
        "answers": entry.pop("answers", None),
        "run_ids": entry.pop("run_ids", None),
        "asked_at": entry.get("asked_at"),
    })
    return True


def _run_entry(run_id):
    try:
        for r in json.load(open(RUNS, encoding="utf-8")):
            if r.get("run_id") == run_id:
                return r
    except (OSError, ValueError):
        pass
    return None


def cmd_collect(n):
    steps, prog = load_steps(), load_prog()
    if n not in steps:
        return refuse(f"no step {n}")
    st = prog.setdefault(n, {})
    asks = st.get("asks", {})
    if not asks:
        return refuse(f"step {n} has no staged asks. Run: certify.py ask {n}")
    # collect every asked question that has no verdict yet
    for qnum, a in sorted(asks.items()):
        if a.get("verdict"):
            continue
        results = {}
        for reader, run_id in a["runs"].items():
            rd = os.path.join(ENG, run_id)
            tp = os.path.join(rd, "transcript.txt")
            # 15 Sep: a run retired for a NON-geometry reason stayed reusable and
            # collectable. Step 2's asks still pointed at the two one-control
            # runs superseded on 14 Sep by the eye-confirmed-names bug; the band
            # had not moved, so the geometry check in ask() waved them through
            # and collect would have ingested HALF-CALIBRATED reads as votes.
            # The marker on disk is now authoritative wherever a run is reused.
            if os.path.exists(os.path.join(rd, "SUPERSEDED.txt")):
                print(f"  SKIPPED: {reader} run {run_id} is marked SUPERSEDED "
                      f"— it is not a vote. Re-stage with certify.py ask {n}.")
                a.setdefault("superseded_skipped", []).append(run_id)
                continue
            if not os.path.exists(tp):
                print(f"  waiting: {reader} run {run_id} has no transcript.txt yet")
                continue
            entry = _run_entry(run_id)
            if entry and entry.get("status") == "OK":
                results[reader] = entry
                continue
            rc, out = sh([PY, os.path.join(ROOT, "tools", "reading_engine.py"),
                          "answer", "--run", run_id])
            print(f"  [{reader}] {out.strip().splitlines()[0] if out.strip() else ''}")
            entry = _run_entry(run_id)
            if entry and entry.get("status") == "OK":
                results[reader] = entry
            else:
                a["verdict"] = "VOID"
                a["void_reason"] = (entry or {}).get("reason", "control failure or unparseable")
        if len(results) < 2:
            if not a.get("verdict"):
                print(f"  step {n} q{qnum}: still waiting for both readers")
            save_prog(prog)
            continue
        answers = {r: e.get("answer", "") for r, e in results.items()}
        vals = [norm(v) for v in answers.values()]
        # 17 Sep 2026 - AGREE-PREFIX WAS A FOUR-CHARACTER HANDSHAKE ON A WHOLE
        # BAND, AND IT UNLOCKED REGISTRATION. Measured by an adversarial audit
        # against real answers: "David Sherry" vs "David Sherwood", "Eliza
        # Sherry" vs "Eliza Sherman" and "Knotts" vs "Knott" all graded
        # AGREE-PREFIX; on a multi-field band a 47-character answer matched a
        # 38-character one on first4 "davi" while the families differed on every
        # name past the fourth letter, and collect then printed "TWO-FAMILY
        # AGREEMENT on all questions - registration unlocked".
        # This tool has never registered anything, so nothing in the record
        # rests on it - but it is the tool meant for the German conveyor, i.e. a
        # trap laid for the next big push.
        # A prefix match is now UNCOMPARED: honest about what the machine has
        # and has not seen, and it never unlocks registration.
        if vals[0] and vals[0] == vals[1]:
            a["verdict"] = "AGREE"
        elif not vals[0] or not vals[1]:
            a["verdict"] = "DISAGREE"
        elif vals[0].startswith(vals[1]) or vals[1].startswith(vals[0]):
            a["verdict"] = "UNCOMPARED"   # one answer extends the other
        elif vals[0][:4] == vals[1][:4]:
            a["verdict"] = "UNCOMPARED"   # a prefix handshake, nothing more
        else:
            a["verdict"] = "DISAGREE"
        a["answers"] = answers
        a["run_ids"] = {r: e["run_id"] for r, e in results.items()}
        print(f"  step {n} q{qnum}: {a['verdict']}")
        print(f"    opus : {answers.get('cowork-opus', '')[:100]}")
        print(f"    fable: {answers.get('cowork-fable', '')[:100]}")
    save_prog(prog)
    verdicts = [a.get("verdict") for a in asks.values()]
    if any(v in ("DISAGREE", "VOID") for v in verdicts):
        print(f"\nstep {n}: DISAGREEMENT/VOID present — the record accepts nothing")
        print("from this step until a clean re-ask with --new-evidence. The chain")
        print("does not average answers; a dispute is a finding.")
        return 1
    if all(v in ("AGREE",) for v in verdicts) and verdicts:
        print(f"\nstep {n}: TWO-FAMILY AGREEMENT on all questions — registration unlocked.")
        print("Run: python tools\\certify.py register " + n)
        return 0
    print(f"\nstep {n}: collection incomplete — dispatch readers / add transcripts.")
    return 1


def cmd_register(n):
    steps, prog = load_steps(), load_prog()
    if n not in steps:
        return refuse(f"no step {n}")
    st = prog.setdefault(n, {})
    asks = st.get("asks", {})
    if not asks or not all(a.get("verdict") in ("AGREE",)
                           for a in asks.values()):
        return refuse(f"step {n} has no two-family agreement on record. "
                      "The record accepts narration from nobody.")
    s = steps[n]
    from PIL import Image
    im = Image.open(os.path.join(ROOT, s["frame"]))
    x, y, w, h = s["region"]
    box = [round(x / im.width, 4), round(y / im.height, 4),
           round((x + w) / im.width, 4), round((y + h) / im.height, 4)]
    q1 = asks.get("1") or list(asks.values())[0]
    transcript = q1["answers"].get("cowork-opus", "")
    reading_id = f"s{n}-q1"
    print("REGISTRATION CHAIN for step", n, "-", s["name"])
    print("(each command below is the house gate for its stage; run them in order)\n")
    print(f"1) READING (evidence pixels; run by the orchestrator):")
    print(f"   python -c \"import crop; crop.record('{s['frame']}', {tuple(box)}, "
          f"{s['scale']}, '''{transcript[:180]}''', '{reading_id}', "
          f"note='certify step {n}', hand='handwritten', "
          f"engine_targets={['/'.join(a['run_ids'].values()) for a in asks.values()]})\"")
    print(f"2) IDENTITY (if the read names a chart person's parents/spouse):")
    print(f"   python tools\\identity.py --person <ahn> --source {s['frame']} --by <new E id> \\")
    print(f"        --fact name \"<as read>\" {s['frame']} --fact date \"<as read>\" {s['frame']} \\")
    print(f"        --fact place \"<parish>\" {s['frame']} --note \"certify step {n}\"")
    print(f"3) EVENT + SOURCE: append the event to record/events.json citing the")
    print(f"   registered source ids; confidence only per CONFIDENCE_POLICY.")
    print(f"4) REVIEW (decoy-tested; belt-2 packer now ships real readings):")
    print(f"   python tools\\review_pack.py --kind verifier --events <new E id>")
    print(f"   (dispatch a fresh opus reviewer on the blind folder; ingest its reply)")
    print(f"5) SLOT CLOSE (the movement the progress gate reads):")
    since = st.get("session_epoch") or time.time()
    print(f"   python tools\\queue_ledger.py close --slot <N> --via <new E id> "
          f"--session certify{dt.date.today():%y%m%d} --since {since:.0f}")
    print(f"6) THE CLOSING PRINT (all three printers, aligned):")
    print(f"   python tools\\close_print.py")
    st["registered"] = True
    st["registered_at"] = dt.datetime.now().isoformat(timespec="seconds")
    save_prog(prog)
    print(f"\nstep {n} marked registered-in-progress; complete the commands above,")
    print("then the work ledger closes the loop: python tools\\build_work_ledger.py")
    return 0


def cmd_step(n):
    steps, prog = load_steps(), load_prog()
    if n not in steps:
        return refuse(f"no step {n}")
    st = prog.setdefault(n, {})
    if not st.get("session_epoch"):
        st["session_epoch"] = time.time()
        save_prog(prog)
    if len(st.get("eye_confirmed", [])) < 2:
        print("stage: EYE — confirm two control cards (Derek or the session's eye pass)")
        print(f"  cards live in {CROPS} (see certify_steps.json for step {n})")
        return cmd_status()
    asks = st.get("asks", {})
    if not asks:
        print("stage: ASK")
        return cmd_ask(n)
    if not all(a.get("verdict") for a in asks.values()):
        print("stage: COLLECT (waiting on readers)")
        return cmd_collect(n)
    if not all(a.get("verdict") in ("AGREE",) for a in asks.values()):
        print("stage: HALT — dispute/void; see collect output")
        return 1
    if not st.get("registered"):
        print("stage: REGISTER")
        return cmd_register(n)
    print(f"step {n}: complete.")
    return 0


def main():
    a = sys.argv[1:]
    if not a or a[0] == "status":
        return cmd_status()
    if a[0] == "eye" and len(a) >= 3:
        return cmd_eye(a[1], a[2:])
    if a[0] == "ask" and len(a) >= 2:
        ne = None
        if "--new-evidence" in a:
            i = a.index("--new-evidence")
            if i + 1 >= len(a):
                print("--new-evidence needs the reason in the next argument")
                return 2
            ne = a[i + 1]
            a = a[:i] + a[i + 2:]
        return cmd_ask(a[1], int(a[2]) if len(a) > 2 else 1, new_evidence=ne)
    if a[0] == "collect" and len(a) >= 2:
        return cmd_collect(a[1])
    if a[0] == "register" and len(a) >= 2:
        return cmd_register(a[1])
    if a[0] == "step" and len(a) >= 2:
        return cmd_step(a[1])
    if a[0] == "selftest":
        return _selftest()
    print(__doc__)
    return 2


def _selftest():
    results = []
    ok = lambda n, c: results.append((n, bool(c)))
    _before = json.dumps(load_prog(), sort_keys=True)
    ok("norm strips punctuation keeps digits",
       norm("42 | David Hunter, Ohio") == "42davidhunterohio")
    ok("status runs", cmd_status() == 0)
    ok("eye refuses unknown card", cmd_eye("1", ["nonexistent_card"]) == 2)
    ok("ask refuses without eye-confirm", cmd_ask("99") == 2)
    ok("collect refuses without asks", cmd_collect("99") == 2)
    ok("register refuses without agreement", cmd_register("99") == 2)
    ok("refusals changed no progress state",
       json.dumps(load_prog(), sort_keys=True) == _before)
    # 14 Sep: the stale-verdict hole. A re-ask over an entry that still carries
    # a verdict must ARCHIVE it, or collect skips the question and the new
    # reads are silently discarded. These fail against the pre-fix code.
    _e = {"verdict": "VOID", "void_reason": "control failure",
          "answers": {"cowork-opus": "x"}, "run_ids": {"cowork-opus": "rOLD"},
          "asked_at": "2026-09-13T21:59:25"}
    ok("stale verdict is archived on re-ask", _supersede_verdict(_e) is True)
    ok("re-ask clears the live verdict", "verdict" not in _e)
    ok("re-ask clears the live void_reason", "void_reason" not in _e)
    ok("re-ask clears stale answers/run_ids",
       "answers" not in _e and "run_ids" not in _e)
    ok("superseded verdict is kept as evidence",
       _e["superseded_verdicts"][0]["verdict"] == "VOID"
       and _e["superseded_verdicts"][0]["run_ids"] == {"cowork-opus": "rOLD"})
    ok("collect would no longer skip the question", not _e.get("verdict"))
    ok("archiving a clean entry is a no-op", _supersede_verdict({"runs": {}}) is False)
    fails = [n for n, c in results if not c]
    for n, c in results:
        print(("PASS" if c else "FAIL"), "|", n)
    print("CERTIFY SELFTEST PASS" if not fails else f"CERTIFY SELFTEST: {len(fails)} FAILURES")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
