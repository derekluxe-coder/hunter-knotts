"""Dispatch an engine run with EVERY image in its folder, not just the target.

THE DEFECT THIS FIXES, AND IT WAS NOT WHERE ANYONE THOUGHT.

NEXT_SESSION.md has recorded for days that "reader_isolation.py takes a single
--image, so the dispatch path for a controlled multi-image run does not exist
yet", and this session repeated that claim after eight controlled runs voided.
**THAT NOTE IS STALE AND THE CLAIM WAS WRONG.** tools/reader_isolation.py has
taken a REPEATED --image since 13 Sep 2026; its own source says so, and it
deliberately keeps the engine's own c1/c2/t1 filenames when more than one image
is passed, precisely so prompt.txt stays valid verbatim.

So the tool was never the problem. THE DISPATCHER WAS: it passed only t1.jpg, so
the reader was handed the target and no control, could not report a control
word, and the engine correctly voided the run for "control failure". Every
reader said unprompted that no control images were supplied - which is what makes
this certain rather than likely, and which should have been read as a dispatch
bug the first time rather than a tool limitation.

THE LESSON, which is the general one: a defect note in a hand-off file is a
claim with a date on it, not a standing fact. This one outlived its own fix by
five days and cost a re-ask that has sat unanswered since 7 September.

usage: python scratch/_s22/dispatch_multi.py <run_id> [<run_id> ...]
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENGINE = os.path.join(ROOT, "scratch", "vision_test", "engine")
MODEL_OF = {"cowork-opus": "opus", "cowork-fable": "fable"}


def dispatch(run_id):
    rd = os.path.join(ENGINE, run_id)
    if not os.path.isdir(rd):
        print("NO SUCH RUN:", run_id)
        return False
    for mark in ("DISCARDED.txt", "SUPERSEDED.txt"):
        if os.path.exists(os.path.join(rd, mark)):
            print("REFUSE %s: folder carries %s - it says do not answer this run" % (run_id, mark))
            return False
    out_path = os.path.join(rd, "transcript.txt")
    if os.path.exists(out_path):
        print("SKIP %s: already has a transcript" % run_id)
        return False
    pend = json.load(open(os.path.join(rd, "pending.json"), encoding="utf-8"))
    reader = pend.get("reader")
    model = MODEL_OF.get(reader)
    if model is None:
        print("SKIP %s: reader %r is not one of the two required families" % (run_id, reader))
        return False

    # EVERY image in the folder, controls FIRST and the target LAST, which is the
    # order the engine's prompt.txt describes and the order its answer parser
    # expects the FINAL CONTROLS line to follow.
    imgs = sorted(f for f in os.listdir(rd) if f.endswith(".jpg"))
    controls = [f for f in imgs if not f.startswith("t")]
    targets = [f for f in imgs if f.startswith("t")]
    ordered = controls + targets

    cmd = [sys.executable, os.path.join(ROOT, "tools", "reader_isolation.py"),
           "--prompt-file", os.path.join(rd, "prompt.txt"),
           "--model", model, "--out", out_path]
    for f in ordered:
        cmd += ["--image", os.path.join(rd, f)]

    print("%s  reader=%s  images=%s" % (run_id, reader, ordered))
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    ok = os.path.exists(out_path) and os.path.getsize(out_path) > 200
    print("   rc=%d saved=%s %ds" % (r.returncode, ok, int(time.time() - t0)))
    if not ok:
        for ln in ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-5:]:
            print("     !", ln[:170])
    return ok


if __name__ == "__main__":
    runs = sys.argv[1:]
    if not runs:
        raise SystemExit("usage: dispatch_multi.py <run_id> [...]")
    good = sum(1 for r in runs if dispatch(r))
    print("\n%d/%d transcripts written" % (good, len(runs)))
