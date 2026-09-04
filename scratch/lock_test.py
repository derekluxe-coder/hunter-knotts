# -*- coding: utf-8 -*-
"""Concurrency proof for reading_engine._locked: 4 processes x 50 locked
read-modify-write appends. Race would lose entries; lock must yield exactly 200."""
import json, os, sys, multiprocessing as mp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import reading_engine as eng

TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lock_test.json")

def worker(wid):
    for i in range(50):
        with eng._locked(TMP):
            data = eng._load(TMP, [])
            data.append(f"w{wid}-{i}")
            eng._save(TMP, data)

if __name__ == "__main__":
    if os.path.exists(TMP): os.unlink(TMP)
    procs = [mp.Process(target=worker, args=(w,)) for w in range(4)]
    [p.start() for p in procs]; [p.join() for p in procs]
    final = json.load(open(TMP))
    ok = len(final) == 200 and len(set(final)) == 200
    print("entries:", len(final), "of 200 | unique:", len(set(final)), "->", "PASS" if ok else "FAIL")
    os.unlink(TMP)
    sys.exit(0 if ok else 1)
