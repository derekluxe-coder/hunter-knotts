import subprocess, sys, os, json, datetime as dt
WS = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(WS, "tools", "reading_engine.py")
OUT = os.path.join(WS, "scratch", "jj_reread_results.json")

RUNS = [
    ("jjr-1112-p2", "scratch/browser_shots/jj_1112_zoom3.png", "Walker"),
    ("jjr-1218-p3", "scratch/browser_shots/jj_1218_p3_hit1.png", "Walker"),
    ("jjr-1218-p2", "scratch/browser_shots/jj_1218_p2_hit2.png", "Walker"),
    ("jjr-1225-p1", "scratch/browser_shots/jj_1225_hit1.png", "Walker"),
    ("jjr-1928-d1221-p5", "scratch/browser_shots/pollysw_d1221_p5_m1.png", "Walker"),
    ("jjr-1928-d1228-p1-m1", "scratch/browser_shots/pollysw_d1228_p1_m1.png", "Walker"),
    ("jjr-1928-d1228-p1-m2", "scratch/browser_shots/pollysw_d1228_p1_m2.png", "Walker"),
    ("jjr-1929-j0111-p3", "scratch/browser_shots/polly_0111_p3_marywalker.png", "Walker"),
]

Q = ("This is a zoomed screenshot of a newspapers.com viewer showing part of one page of The "
     "Jessamine Journal (Nicholasville, Kentucky). The viewer is centered on a highlighted "
     "search match of the word 'Walker'. Transcribe ALL visible text word for word, top to "
     "bottom, marking unclear words [?]. Then state in one line what kind of item the "
     "highlighted 'Walker' match belongs to (death notice/obituary, social/personal note, "
     "school list, advertisement, legal notice, sports, other). Never guess a word.")

for rid, img, expect in RUNS:
    cmd = [sys.executable, ENG, "ask", "--id", rid, "--image", img,
           "--region", "150,60,1100,730", "--scale", "1", "--question", Q,
           "--control", f"name=m;image={img};region=453,321,480,200;expect={expect}",
           "--reader", "claude-sonnet"]
    print("=== RUN", rid, "===")
    p = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", timeout=1500)
    tail = (p.stdout or "")[-500:]
    print(tail)
    r = json.load(open(OUT)) if os.path.exists(OUT) else []
    r.append({"rid": rid, "image": img, "out": (p.stdout or "")[-3000:], "stderr": (p.stderr or "")[-500:],
              "ts": dt.datetime.now().isoformat(timespec="seconds")})
    json.dump(r, open(OUT, "w"), indent=1)
print("DONE")
