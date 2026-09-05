#!/usr/bin/env python3
"""g12_bands — Generation XII hunt: read the shepherd's-marriage window
(03159 frames 04_0021-0030, ~1715-1730) page by page, three native-res
bands per page, controlled (Georgi word), sonnet bulk tier.

Per NEXT_SESSION 4 Sep: read every page, every entry, tight crops, flag
ANY Brünner/Brüner entry — a Mechenried marriage entry names BOTH sets of
parents (slots 2640-2643). Bands stay under ~4MP (sub-reader preview limit,
root cause confirmed 3 Sep).

Driver: 3 concurrent engine calls max (standing reminder). Appends every
completed band to scratch/read_log.jsonl; writes verdicts to
scratch/g12_bands_results.json; coverage ledger updated only for frames
whose BOTH pages completed all three bands with controls OK.
"""
import concurrent.futures as cf
import datetime as dt
import json
import os
import subprocess
import sys
import threading

import numpy as np  # noqa: F401  (kept for band math parity with calibration scripts)
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)
FRAMES = [f"03159_04_{i:04d}" for i in range(21, 31)]
GEORGI = ("scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__"
          "20260903_205425/c2.jpg")
RESULTS = "scratch/g12_bands_results.json"
LOCK = threading.Lock()

QUESTION = ("This is ONE BAND (a horizontal third) of a page of the Mechenried parish "
            "MARRIAGE register, around 1715-1730, in Latin with German surnames in "
            "Kurrent hand. First state the month header visible above or inside this "
            "band, if any. Then transcribe EVERY marriage entry fully or partly inside "
            "this band, top to bottom. For each entry: (1) the date as written; "
            "(2) groom's forename and SURNAME letter by letter; (3) bride's forename and "
            "SURNAME letter by letter; (4) any residence, occupation or parents named. "
            "Mark strokes that will not resolve as [?] and do not guess or force a "
            "familiar name. If a surname begins B-r-u (Bru-, Brü-, Brue-), say so "
            "EXPLICITLY and give its letters one by one. If the band is blank or has no "
            "text, answer exactly NO ENTRIES.")


def band_regions(path):
    im = Image.open(path)
    W, H = im.size
    half = W // 2
    third = H // 3
    out = []
    for side, x0, w in (("L", 0, half), ("R", half, W - half)):
        for bi in range(3):
            y0 = bi * third
            y1 = min(H, (bi + 1) * third + 40)  # 40px overlap so entries at band edges survive
            out.append((f"{side}{bi+1}", x0, y0, w, y1 - y0))
    return out, (W, H)


def run_band(frame, band_id, region):
    tag = f"{frame}-{band_id}"
    cmd = [sys.executable, "tools/reading_engine.py", "ask",
           "--id", f"g12-{tag}",
           "--image", f"scratch/matricula/{frame}.jpg",
           "--region", ",".join(str(v) for v in region),
           "--scale", "1", "--question", QUESTION,
           "--control", f"name=georgi;image={GEORGI};expect=Georgi",
           "--reader", "claude-sonnet"]
    try:
        p = subprocess.run(cmd, cwd=WS, capture_output=True, text=True,
                           encoding="utf-8", timeout=1200)
        out = p.stdout or ""
        ok = "CONTROLS PASSED" in out
        ans = ""
        for line in out.splitlines():
            if line.startswith("CONTROLS PASSED — answer:"):
                ans = line.split("answer:", 1)[1].strip()
        rec = {"tag": tag, "ok": ok, "answer": ans,
               "rc": p.returncode, "err": (p.stderr or "")[:300]}
    except subprocess.TimeoutExpired:
        rec = {"tag": tag, "ok": False, "answer": "",
               "rc": None, "err": "driver timeout 1200s"}
    with LOCK:
        res = json.load(open(RESULTS, encoding="utf-8")) if os.path.exists(RESULTS) else []
        res.append(rec)
        json.dump(res, open(RESULTS, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        with open("scratch/read_log.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "file": os.path.abspath(f"scratch/matricula/{frame}.jpg"),
                "band": tag, "engine_ok": rec["ok"],
                "lines": len(rec["answer"]) // 40,  # rough proxy, evidence is the run dir
                "ts": dt.datetime.now().isoformat(timespec="seconds")}) + "\n")
    flag = ""
    low = rec["answer"].lower()
    if "b-r-u" in low or "brü" in low or "brue" in low or "bru " in low or "brün" in low:
        flag = "  *** POSSIBLE BRU ***"
    print(f"{tag}: {'OK' if rec['ok'] else 'VOID'}{flag}", flush=True)
    return rec


def main():
    jobs = []
    for fr in FRAMES:
        path = f"scratch/matricula/{fr}.jpg"
        if not os.path.exists(path):
            print(f"MISSING FRAME {path}", flush=True)
            continue
        regions, size = band_regions(path)
        mp = size[0] / 2 * size[1] / 1e6
        assert mp < 4.05, f"{fr} half-page {mp:.2f}MP exceeds sub-reader limit"
        for band_id, x, y, w, h in regions:
            jobs.append((fr, band_id, (x, y, w, h)))
    print(f"{len(jobs)} band reads, 3 concurrent", flush=True)
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(run_band, fr, b, r) for fr, b, r in jobs]
        for f in cf.as_completed(futs):
            f.result()
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
