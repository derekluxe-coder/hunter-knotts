"""fan_out — parallel bulk reading scans (the night-shift multiplier).

Takes a JSON job list, runs N concurrent headless Claude readers (each in its
own blind folder, controls first, per reading_engine), and writes results to
a JSONL. Since 5 Sep 2026 there is NO cheap tier (Sonnet removed on Derek's word):
every job runs at claude-opus with controls. Decisive words still go through
reading_engine.py ONE at a time so the one-vote rule holds.

Job shape:
  {"id": "...", "image": "path.jpg" | "base": "IIIFID", "region": [x,y,w,h],
   "scale": 3, "question": "...",
   "controls": [{"name": "g", "base": "...", "region": [...], "expect": "Georgi"},
                {"name": "b", "base": "...", "region": [...], "expect": "B"}]}

Usage:
  python tools/fan_out.py jobs.json --workers 3 --tier bulk
  python tools/fan_out.py jobs.json --workers 2 --tier scan   # scan = no controls
Results: scratch/vision_test/engine/fanout_<tier>_<ts>.jsonl
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reading_engine as re_eng

RESULTS_LOCK = threading.Lock()


def run_job(job: dict, tier: str, results_path: str) -> dict:
    run_id = f"{job['id']}__fanout-{tier}__{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    run_dir = os.path.join(re_eng.ENG, run_id)
    target = {"question": job["question"]}
    if job.get("image"):
        target["image"] = job["image"]
        target["region"] = job.get("region")
    else:
        target["base"] = job["base"]
        target["region"] = job.get("region") or job.get("coords")
    target["scale"] = job.get("scale", 2)
    controls = [{"name": c.get("name", f"c{i+1}"), "base": c.get("base"),
                 "image": c.get("image"), "region": c.get("region"),
                 "expect": c["expect"]} for i, c in enumerate(job.get("controls", []))]
    try:
        entries = re_eng.build_blind_folder(run_dir, target, controls)
        prompt = re_eng.make_prompt(entries, job["question"])
        open(os.path.join(run_dir, "prompt.txt"), "w", encoding="utf-8").write(prompt)
        # 5 Sep 2026: Sonnet removed on Derek's word - there is no bulk tier. Every fan-out job runs
        # at a strong reader with controls, or it does not run. (A cheap "nothing here" once closed a lead.)
        reader = "claude-opus"
        out, err = re_eng.run_claude(reader, prompt, run_dir)
        open(os.path.join(run_dir, "transcript.txt"), "w", encoding="utf-8").write(out)
        parsed = re_eng.parse_final(out) or {}
        checks = {}
        if controls:
            checks = {f: re_eng._agrees(parsed.get("controls", {}).get(f, ""),
                                        entries[f]["expect"], entries[f].get("mode", "word"))
                      for f, e in entries.items() if e["role"] == "control"}
        rec = {"id": job["id"], "run_id": run_id, "reader": reader, "tier": tier,
               "controls": parsed.get("controls", {}), "controls_ok": all(checks.values()) if checks else None,
               "answer": parsed.get("target", ""), "confidence": parsed.get("confidence", ""),
               "run_dir": run_dir}
    except Exception as e:
        rec = {"id": job.get("id"), "error": f"{type(e).__name__}: {e}"}
    with RESULTS_LOCK:
        with open(results_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--tier", default="bulk", choices=["bulk", "scan"])
    a = ap.parse_args()
    jobs = json.load(open(a.jobs, encoding="utf-8"))
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    results = os.path.join(re_eng.ENG, f"fanout_{a.tier}_{ts}.jsonl")
    print(f"fan_out: {len(jobs)} jobs, {a.workers} workers, tier={a.tier} -> {results}")
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for rec in ex.map(lambda j: run_job(j, a.tier, results), jobs):
            status = "CTRL-FAIL" if rec.get("controls_ok") is False else ("ERR" if "error" in rec else "OK")
            print(f"  [{status}] {rec.get('id')}: {str(rec.get('answer', rec.get('error','')))[:90]}")
    print("done ->", results)


if __name__ == "__main__":
    main()
