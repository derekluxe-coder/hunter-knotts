"""Dispatch every staged run through tools/reader_isolation.py, in parallel.

Staging (ask) and ingestion (answer) both write the shared engine ledger, so
they stay sequential elsewhere. Dispatch only writes each run's own
transcript.txt, so it is safe to run concurrently - capped, so twelve reader
subprocesses do not all land at once.

A lockfile refuses a second copy of this script: two concurrent dispatches
over the same run folders would overwrite each other's transcripts mid-read.
"""
import json
import os
import subprocess
import sys
import threading
import queue

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENGINE = os.path.join(ROOT, "scratch", "vision_test", "engine")
LOGDIR = os.path.join(ROOT, "scratch", "_s20", "dispatch_logs")
LOCK = os.path.join(ROOT, "scratch", "_s20", ".dispatch.lock")
MAX_CONCURRENT = 6

os.makedirs(LOGDIR, exist_ok=True)

if os.path.exists(LOCK):
    print("REFUSED: %s exists - a dispatch is already running. "
          "Delete it only if you have confirmed no reader is live." % LOCK)
    sys.exit(2)
open(LOCK, "w").write(str(os.getpid()))

MODEL_OF = {"cowork-opus": "opus", "cowork-fable": "fable"}

runs = [r.strip() for r in open(os.path.join(ROOT, "scratch", "_s20",
                                             "staged_runs.txt")) if r.strip()]

work = queue.Queue()
for run_id in runs:
    run_dir = os.path.join(ENGINE, run_id)
    pend = json.load(open(os.path.join(run_dir, "pending.json")))
    reader = pend.get("reader")
    model = MODEL_OF.get(reader)
    if model is None:
        print("SKIP %s: unknown reader %r" % (run_id, reader))
        continue
    work.put((run_id, run_dir, reader, model))

results = []
lock = threading.Lock()


def worker():
    while True:
        try:
            run_id, run_dir, reader, model = work.get_nowait()
        except queue.Empty:
            return
        out_path = os.path.join(run_dir, "transcript.txt")
        cmd = [sys.executable, os.path.join(ROOT, "tools", "reader_isolation.py"),
               "--prompt-file", os.path.join(run_dir, "prompt.txt"),
               "--image", os.path.join(run_dir, "t1.jpg"),
               "--model", model,
               "--out", out_path,
               "--require-regex", "FINAL CONTROLS"]
        log_path = os.path.join(LOGDIR, run_id + ".log")
        with open(log_path, "w") as log:
            proc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT,
                                  cwd=ROOT, timeout=3000)
        ok = proc.returncode == 0 and os.path.exists(out_path)
        with lock:
            results.append((run_id, reader, proc.returncode, ok))
            print("%-28s %-13s exit=%s saved=%s" % (run_id, reader,
                                                    proc.returncode, ok),
                  flush=True)
        work.task_done()


threads = [threading.Thread(target=worker) for _ in range(MAX_CONCURRENT)]
for t in threads:
    t.start()
for t in threads:
    t.join()

os.remove(LOCK)
good = sum(1 for _, _, _, ok in results if ok)
print("\nDISPATCH COMPLETE: %d/%d transcripts saved" % (good, len(runs)))
for run_id, reader, rc, ok in results:
    if not ok:
        print("  FAILED %s (%s) rc=%s - see %s/%s.log" % (run_id, reader, rc,
                                                          LOGDIR, run_id))
