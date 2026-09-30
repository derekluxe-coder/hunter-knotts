"""Dispatch engine runs to blind readers whose working directory is a GIT WORKTREE.

Operator note to session 294d68b4, 30 Sep 2026 (an operator's instruction, not Derek's words):
"Isolate readers and reviewers in worktrees. One registrar."

WHY AN ORPHAN WORKTREE, NOT A CHECKOUT (measured 30 Sep, scratch/_s0930b/probe_*.json):
a normal worktree checks out NEXT_SESSION.md, which quotes earlier readers' answers,
and CLAUDE.md, which tells whoever reads it to read NEXT_SESSION.md first. An orphan
branch with no commits gives the reader a real worktree of this repository with NO
files, NO CLAUDE.md and NO commit subjects. What the probe showed a worktree reader
sees that a temp-dir reader does not, and what this script does about each:
  * branch name          -> neutral per-run name (w<serial>)
  * git user.name        -> overridden to 'reader' for the reader process only
                            (GIT_CONFIG_COUNT env; the repo config is untouched)
  * the MAIN project's memory directory (Claude Code maps a worktree to its main
    repo) -> refuse to dispatch unless that directory is EMPTY (fail closed)

The reader itself is unchanged: tools/reader_isolation.py (Read-only tools, prompt on
stdin, refuses Z.ai routing, refuses a wrong-family or unattributable reply, writes the
provenance sidecar). Only its TEMP root moves into the worktree, so its hk_blind_* dir -
the reader's cwd - is inside the worktree. After each run the transcript Claude Code
kept for that reader is located and its recorded cwd checked against the worktree:
a run whose cwd cannot be shown to be inside its worktree is reported NOT ISOLATED.

usage: python scratch/_s0930b/wt_dispatch.py <run_id> [<run_id> ...] [--jobs N]
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENGINE = os.path.join(ROOT, "scratch", "vision_test", "engine")
WT_ROOT = r"C:\Users\derek\wt_r"
MEMORY = os.path.expanduser(r"~\.claude\projects\C--Users-derek-hunter-knotts\memory")
PROJECTS = os.path.expanduser(r"~\.claude\projects")
MODEL_OF = {"cowork-opus": "opus", "cowork-fable": "fable"}
GIT_LOCK = threading.Lock()


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)


def find_session(wt, since):
    """The transcript Claude Code wrote for a reader whose cwd was under `wt`."""
    needle = wt.replace("\\", "\\\\").lower()
    hits = []
    for f in glob.glob(os.path.join(PROJECTS, "*", "*.jsonl")):
        try:
            if os.path.getmtime(f) < since - 5:
                continue
            with open(f, encoding="utf-8", errors="replace") as fh:
                head = fh.read(200000)
        except OSError:
            continue
        for line in head.splitlines():
            if '"cwd"' not in line:
                continue
            try:
                cwd = json.loads(line).get("cwd") or ""
            except ValueError:
                continue
            if cwd.lower().startswith(wt.lower()):
                hits.append((f, cwd))
                break
    return hits


def dispatch(run_id):
    rd = os.path.join(ENGINE, run_id)
    rec = {"run_id": run_id}
    if not os.path.isdir(rd):
        return {**rec, "status": "REFUSED", "why": "no such run"}
    for mark in ("DISCARDED.txt", "SUPERSEDED.txt"):
        if os.path.exists(os.path.join(rd, mark)):
            return {**rec, "status": "REFUSED", "why": f"folder carries {mark}"}
    out_path = os.path.join(rd, "transcript.txt")
    if os.path.exists(out_path):
        return {**rec, "status": "SKIP", "why": "already has a transcript"}
    pend = json.load(open(os.path.join(rd, "pending.json"), encoding="utf-8"))
    model = MODEL_OF.get(pend.get("reader"))
    if model is None:
        return {**rec, "status": "REFUSED", "why": f"reader {pend.get('reader')!r} not a required family"}
    if os.path.isdir(MEMORY) and os.listdir(MEMORY):
        return {**rec, "status": "REFUSED",
                "why": f"project memory dir is not empty ({os.listdir(MEMORY)}); a worktree reader would inherit it"}

    # the engine reuses a serial across PENDING runs (r0618 x7 on 30 Sep); the time part makes it unique
    branch = "w" + run_id.split("_")[0][1:] + "-" + run_id.split("_")[-1]
    wt = os.path.join(WT_ROOT, branch)
    with GIT_LOCK:
        r = git("worktree", "add", "--orphan", "-b", branch, wt)
    if r.returncode != 0:
        return {**rec, "status": "FAILED", "why": "worktree add: " + (r.stderr or r.stdout).strip()[-300:]}
    rec.update(worktree=wt, branch=branch)
    try:
        imgs = sorted(f for f in os.listdir(rd) if f.endswith(".jpg"))
        ordered = [f for f in imgs if not f.startswith("t")] + [f for f in imgs if f.startswith("t")]
        cmd = [sys.executable, os.path.join(ROOT, "tools", "reader_isolation.py"),
               "--prompt-file", os.path.join(rd, "prompt.txt"),
               "--model", model, "--out", out_path]
        for f in ordered:
            cmd += ["--image", os.path.join(rd, f)]
        env = dict(os.environ, TMP=wt, TEMP=wt, TMPDIR=wt, GIT_CONFIG_COUNT="1",
                   GIT_CONFIG_KEY_0="user.name", GIT_CONFIG_VALUE_0="reader", PYTHONUTF8="1")
        t0 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=1800, env=env, cwd=ROOT)
        rec.update(rc=p.returncode, seconds=int(time.time() - t0), images=ordered, model=model)
        saved = os.path.exists(out_path) and os.path.getsize(out_path) > 200
        rec["saved"] = saved
        if not saved:
            rec["tail"] = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()[-6:]
        hits = find_session(wt, t0)
        rec["sessions"] = [{"file": f, "cwd": c} for f, c in hits]
        rec["isolated"] = bool(hits) and all(c.lower().startswith(wt.lower()) for _, c in hits)
        rec["status"] = "OK" if saved and rec["isolated"] else ("NOT ISOLATED" if saved else "FAILED")
    finally:
        with GIT_LOCK:
            rm = git("worktree", "remove", "--force", wt)
            br = git("branch", "-D", branch)
        rec["teardown"] = {"worktree_remove_rc": rm.returncode, "branch_delete_rc": br.returncode}
        if os.path.isdir(wt):
            shutil.rmtree(wt, ignore_errors=True)
    json.dump(rec, open(os.path.join(rd, "worktree.json"), "w", encoding="utf-8"), indent=1)
    return rec


if __name__ == "__main__":
    args = sys.argv[1:]
    jobs = 4
    if "--jobs" in args:
        i = args.index("--jobs"); jobs = int(args[i + 1]); del args[i:i + 2]
    if not args:
        raise SystemExit(__doc__)
    os.makedirs(WT_ROOT, exist_ok=True)
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        results = list(ex.map(dispatch, args))
    for r in results:
        print(json.dumps({k: r.get(k) for k in ("run_id", "status", "model", "rc", "seconds",
                                                 "isolated", "branch", "why", "tail")}))
    good = sum(1 for r in results if r.get("status") == "OK")
    print(f"\n{good}/{len(results)} transcripts written by a reader shown to be inside its worktree")
