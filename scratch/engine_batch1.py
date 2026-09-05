import subprocess, sys, os, time
WS = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(WS, "tools", "reading_engine.py")

# (id, image, target_region, control_region, expect, question, reader)
RUNS = [
    ("frank-obit-1977-ct", "scratch/browser_shots/frank_obit_mid.png",
     "200,100,1000,650", "540,350,320,140", "Frank Stephens",
     "This is a 1977 newspaper obituary column. Transcribe the FRANK STEPHENS obituary word for word, marking unclear words [?]. Capture: residence line, death place/day, age, years a resident, birthplace, wife, children, grandchildren, brothers/sisters with towns, services.",
     "claude-opus"),
    ("frank-bday-1976-ct", "scratch/browser_shots/frank_ct_1976.png",
     "200,100,1000,650", "540,350,320,140", "Frank Stephens",
     "This is a 1976 newspaper community-column item. Transcribe the item mentioning Frank Stephens word for word, marking unclear words [?]. Capture: the birthday, the age, the town, and any named relatives.",
     "claude-sonnet"),
    ("jj-brooklyn-1908-item", "scratch/browser_shots/jj_1225_hit1.png",
     "200,100,1000,650", "540,350,320,140", "Walker",
     "This is a 1908 Kentucky newspaper community column (Brooklyn, Jessamine Co.). Transcribe word for word the item containing the highlighted 'Walker' match, including its dateline, marking unclear words [?].",
     "claude-sonnet"),
    ("jj-jamesm-walker-obit-1929", "scratch/browser_shots/polly_0111_p3_marywalker.png",
     "200,100,1000,650", "540,350,320,140", "Walker",
     "This is an 11 Jan 1929 Kentucky newspaper obituary (The Jessamine Journal). Transcribe the JAMES M. WALKER obituary word for word, marking unclear words [?]. Capture: birth date/place, death date/place, age, marriage date, wife's name, children, survivors, burial.",
     "claude-sonnet"),
]

for rid, img, tgt, ctl, expect, q, reader in RUNS:
    cmd = [sys.executable, ENG, "ask", "--id", rid, "--image", img,
           "--region", tgt, "--scale", "1", "--question", q,
           "--control", f"name=m;image={img};region={ctl};expect={expect}",
           "--reader", reader]
    print("=== RUN", rid, "===")
    p = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", timeout=1500)
    print(p.stdout[-800:] if p.stdout else "", p.stderr[-400:] if p.returncode else "")
