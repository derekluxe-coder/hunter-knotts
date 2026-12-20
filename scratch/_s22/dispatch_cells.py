"""Dispatch this session's staged runs through tools/reader_isolation.py.

A LOCKFILE refuses a second copy: two concurrent dispatches over the same run
folders would overwrite each other's transcript.txt mid-read, which has happened
on this project before.

Concurrency is capped so twelve reader subprocesses do not all land at once.
Each run writes only its OWN transcript.txt, so parallel dispatch is safe;
staging and ingestion both touch the shared engine ledger and stay sequential.
"""
import json
import os
import queue
import subprocess
import sys
import threading
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENGINE = os.path.join(ROOT, "scratch", "vision_test", "engine")
LOCK = os.path.join(ROOT, "scratch", "_s22", ".dispatch_cells.lock")
MAX_CONCURRENT = 6

WANTED = {"HUT386-father-cell","HUT386-mother-cell","HUT386-informant-cell",
          "GAR387-father-cell","GAR387-mother-cell","GAR387-informant-cell"}
MODEL_OF = {"cowork-opus": "opus", "cowork-fable": "fable"}

if os.path.exists(LOCK):
    sys.exit("REFUSED: %s exists - a dispatch is already running. Delete it only "
             "if you have confirmed no reader is live." % LOCK)
open(LOCK, "w").write(str(os.getpid()))

try:
    work = queue.Queue()
    found = []
    for name in sorted(os.listdir(ENGINE)):
        rd = os.path.join(ENGINE, name)
        pj = os.path.join(rd, "pending.json")
        if not os.path.isdir(rd) or not os.path.exists(pj):
            continue
        try:
            pend = json.load(open(pj, encoding="utf-8"))
        except Exception:
            continue
        if pend.get("target_id") not in WANTED and pend.get("id") not in WANTED:
            continue
        if os.path.exists(os.path.join(rd, "transcript.txt")):
            continue
        reader = pend.get("reader")
        model = MODEL_OF.get(reader)
        if model is None:
            print("SKIP %s: reader %r is not one of the two required families" % (name, reader))
            continue
        tid = pend.get("target_id") or pend.get("id")
        found.append((name, tid, reader))
        work.put((name, rd, tid, reader, model))

    print("dispatching %d run(s):" % len(found))
    for name, tid, reader in found:
        print("   %-34s %-16s %s" % (name, tid, reader))
    print()

    results = []
    rlock = threading.Lock()

    def worker():
        while True:
            try:
                run_id, rd, tid, reader, model = work.get_nowait()
            except queue.Empty:
                return
            out_path = os.path.join(rd, "transcript.txt")
            images = [f for f in sorted(os.listdir(rd)) if f.endswith(".jpg")]
            # the engine's prompt refers to the images by their neutral names;
            # reader_isolation takes ONE --image, so pass the TARGET (t1) and let
            # the control ride in the same folder copy.
            target = os.path.join(rd, "t1.jpg")
            cmd = [sys.executable, os.path.join(ROOT, "tools", "reader_isolation.py"),
                   "--prompt-file", os.path.join(rd, "prompt.txt"),
                   "--image", target,
                   "--model", model,
                   "--out", out_path]
            t0 = time.time()
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
            ok = os.path.exists(out_path) and os.path.getsize(out_path) > 200
            with rlock:
                results.append((run_id, tid, reader, r.returncode, ok, int(time.time() - t0)))
                print("  %-34s %-16s %-13s rc=%d saved=%s %ds"
                      % (run_id, tid, reader, r.returncode, ok, int(time.time() - t0)))
                if not ok:
                    tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-4:]
                    for ln in tail:
                        print("        !", ln[:150])
            work.task_done()

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(MAX_CONCURRENT)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print("\nSUMMARY")
    good = [r for r in results if r[4]]
    print("  %d/%d transcripts written" % (len(good), len(results)))
    for run_id, tid, reader, rc, ok, secs in results:
        if not ok:
            print("  FAILED: %s %s %s rc=%d" % (run_id, tid, reader, rc))
finally:
    if os.path.exists(LOCK):
        os.remove(LOCK)
