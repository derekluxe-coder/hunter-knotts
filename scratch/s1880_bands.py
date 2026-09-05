#!/usr/bin/env python3
"""s1880_bands — the 1880 Stephens row re-read (FIRST MOVES #2, 4 Sep PM state).

media/296 (Ancestry tile capture, 3904x4608 native) re-sliced as FULL-WIDTH
HORIZONTAL bands (~3904x922 = 3.6MP, under the 4MP sub-reader preview limit)
instead of the failed vertical strips. Georgi control on every run. Sonnet
bulk tier. Verdicts to scratch/s1880_results.json; every completed band
appended to scratch/read_log.jsonl.

Target: the dwelling-91 household rows — verify 'Wm. H. Stephen head /
Filinda wife / Harry(8) son' + all co-resident children; birthplace columns.
"""
import concurrent.futures as cf
import datetime as dt
import json
import os
import subprocess
import sys
import threading

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)
PAGE = "snap/main/media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg"
GEORGI = ("scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__"
          "20260903_205425/c2.jpg")
RESULTS = "scratch/s1880_results.json"
LOCK = threading.Lock()

QUESTION = ("This is ONE horizontal BAND of a native-resolution page of the 1880 U.S. census, "
            "New Albany, Floyd County, Indiana (Lower Seventh Street area). Look for the "
            "household at dwelling 91 (family 91): head 'Wm. H. Stephen(s)' (b. England, ~50), "
            "wife 'Filinda' (~47, b. Ohio), children incl. 'Harry' (8). If ANY part of that "
            "household is inside this band, transcribe EVERY visible census row exactly: each "
            "person's name, relationship, age, sex, birthplace, father's and mother's "
            "birthplace, occupation. Report any DIFFERENCE from the expectation above. Mark "
            "illegible items [?] and never guess. If the household is NOT in this band, "
            "transcribe the FIRST and LAST surname visible in the band (so neighbors can be "
            "mapped) and answer NOT HERE.")

BANDS = []


def make_bands():
    im = Image.open(PAGE)
    W, H = im.size
    n, overlap = 5, 60
    step = (H + overlap * (n - 1)) // n
    os.makedirs("scratch/s1880_bands", exist_ok=True)
    for i in range(n):
        y0 = max(0, i * (step - overlap))
        y1 = min(H, y0 + step)
        p = f"scratch/s1880_bands/band_{i}.png"
        im.crop((0, y0, W, y1)).save(p)
        BANDS.append((i, p, y0, y1))
        print(f"band {i}: y {y0}-{y1} ({W}x{y1 - y0} = {(W * (y1 - y0)) / 1e6:.2f}MP)")


def run_band(i, path, y0, y1):
    rid = f"s1880-band{i}"
    eng = os.path.join(WS, "tools", "reading_engine.py")
    w, h = Image.open(path).size
    cmd = [sys.executable, eng, "ask", "--id", rid, "--image", path,
           "--region", f"0,0,{w},{h}", "--scale", "1", "--question", QUESTION,
           "--control", f"name=georgi;image={GEORGI};expect=Georgi",
           "--reader", "claude-sonnet"]
    p = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", timeout=1500)
    out = (p.stdout or "") + "\n--stderr--\n" + (p.stderr or "")
    with LOCK:
        r = json.load(open(RESULTS)) if os.path.exists(RESULTS) else []
        r.append({"band": i, "y": [y0, y1], "file": path, "out": out[-2000:],
                  "ts": dt.datetime.now().isoformat(timespec="seconds")})
        json.dump(r, open(RESULTS, "w"), indent=1)
    with open("scratch/read_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"file": path, "band": i, "y": [y0, y1],
                            "ts": dt.datetime.now().isoformat(timespec="seconds"),
                            "run": rid}) + "\n")
    print(f"band {i} done: {(p.stdout or '')[-200:]!r}")


if __name__ == "__main__":
    make_bands()
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(lambda b: run_band(*b), BANDS))
    print("ALL BANDS DONE")
