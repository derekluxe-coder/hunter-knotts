import subprocess, sys, os, json, datetime as dt
WS = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(WS, "tools", "reading_engine.py")
OUT = os.path.join(WS, "scratch", "round2_results.json")
GEORGI = ("scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__"
          "20260903_205425/c2.jpg")

RUNS = [
    # opus decisive: the 1880 household rows (chart-grade)
    ("s1880-band4-decisive", "claude-opus", "scratch/s1880_bands/band_4.png",
     None, GEORGI, "Georgi",
     ("This is the bottom band of a native-resolution 1880 U.S. census page, New Albany, Floyd County, Indiana. "
      "Find the household headed by Wm. H. Stephen(s) with wife Filinda and son Harry (8). Transcribe THAT household's "
      "rows LETTER-PERFECT, every column: dwelling/family numbers, each name as spelled, relationship, sex, age, "
      "birthplace, father's birthplace, mother's birthplace, occupation, and any illness/school columns. Mark "
      "unresolvable items [?]. Also give the surnames of the households immediately above and below."),
     "re-sliced full-width horizontal band replaces failed vertical strips"),
    # frank pages, wider control
    ("frank-obit-1977-ct", "claude-sonnet", "scratch/browser_shots/frank_obit_mid.png",
     "340,260,700,300", None, "Frank Stephens",
     ("This is a zoomed screenshot of a newspapers.com viewer: Concord Transcript (California), 30 Nov 1977, page 11, "
      "centered on a highlighted search match for 'Frank Stephens'. Transcribe ALL visible text word for word, marking "
      "unclear words [?]. State what kind of item the highlighted match is in (obituary/death notice, sports roster, "
      "news story, ad, other). If it is an obituary, capture every identity detail (age, residence, birthplace, kin)."),
     "wider control crop so the highlighted match is inside the control box"),
    ("frank-bday-1976-ct", "claude-sonnet", "scratch/browser_shots/frank_ct_1976.png",
     "340,260,700,300", None, "Frank Stephens",
     ("This is a zoomed screenshot of a newspapers.com viewer: Concord Transcript (California), 4 Jun 1976, page 3, "
      "centered on a highlighted search match for 'Frank Stephens'. Transcribe ALL visible text word for word, marking "
      "unclear words [?]. State what kind of item the highlighted match is in and every identity detail visible."),
     "wider control crop so the highlighted match is inside the control box"),
    # JJ VOID re-asks, wider control
    ("jjr-1218-p3", "claude-sonnet", "scratch/browser_shots/jj_1218_p3_hit1.png",
     "340,260,700,300", None, "Walker",
     ("Zoomed newspapers.com screenshot: The Jessamine Journal (Ky.), 18 Dec 1908, page 3, centered on a highlighted "
      "'Walker' match. Transcribe ALL visible text word for word, marking unclear words [?]. State what kind of item "
      "the highlighted match belongs to (death notice/obit, social note, list, ad, legal, sports, other)."),
     "wider control crop"),
    ("jjr-1218-p2", "claude-sonnet", "scratch/browser_shots/jj_1218_p2_hit2.png",
     "340,260,700,300", None, "Walker",
     ("Zoomed newspapers.com screenshot: The Jessamine Journal (Ky.), 18 Dec 1908, page 2, centered on a highlighted "
      "'Walker' match. Transcribe ALL visible text word for word, marking unclear words [?]. State what kind of item "
      "the highlighted match belongs to."),
     "wider control crop"),
    ("jjr-1225-p1", "claude-sonnet", "scratch/browser_shots/jj_1225_hit1.png",
     "340,260,700,300", None, "Walker",
     ("Zoomed newspapers.com screenshot: The Jessamine Journal (Ky.), 25 Dec 1908, page 1, centered on a highlighted "
      "'Walker' match. Transcribe ALL visible text word for word, marking unclear words [?]. State what kind of item "
      "the highlighted match belongs to (esp. whether it is any death notice/obituary)."),
     "wider control crop"),
    ("jjr-1928-d1221-p5", "claude-sonnet", "scratch/browser_shots/pollysw_d1221_p5_m1.png",
     "340,260,700,300", None, "Walker",
     ("Zoomed newspapers.com screenshot: The Jessamine Journal (Ky.), 21 Dec 1928, page 5, centered on a highlighted "
      "'Walker' match. Transcribe ALL visible text word for word, marking unclear words [?]. State what kind of item "
      "the highlighted match belongs to (esp. whether it is any death notice/obituary)."),
     "wider control crop"),
    ("jjr-1928-d1228-p1-m2", "claude-sonnet", "scratch/browser_shots/pollysw_d1228_p1_m2.png",
     "340,260,700,300", None, "Walker",
     ("Zoomed newspapers.com screenshot: The Jessamine Journal (Ky.), 28 Dec 1928, page 1, centered on a highlighted "
      "'Walker' match. Transcribe ALL visible text word for word, marking unclear words [?]. State what kind of item "
      "the highlighted match belongs to."),
     "wider control crop"),
]

from PIL import Image
for rid, reader, img, ctlregion, ctlimg, expect, q, newev in RUNS:
    w, h = Image.open(os.path.join(WS, img)).size
    cimg = ctlimg or img
    cmd = [sys.executable, ENG, "ask", "--id", rid, "--image", img,
           "--region", f"0,0,{w},{h}", "--scale", "1", "--question", q,
           "--control", f"name=c;image={cimg}" + (f";region={ctlregion}" if ctlregion else "") + f";expect={expect}",
           "--reader", reader, "--new-evidence", newev]
    print("=== RUN", rid, "===")
    p = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", timeout=1500)
    print((p.stdout or "")[-400:])
    r = json.load(open(OUT)) if os.path.exists(OUT) else []
    r.append({"rid": rid, "image": img, "out": (p.stdout or "")[-3000:], "stderr": (p.stderr or "")[-300:],
              "ts": dt.datetime.now().isoformat(timespec="seconds")})
    json.dump(r, open(OUT, "w"), indent=1)
print("ROUND2 DONE")
