import json, os, subprocess, time
from datetime import datetime, timezone
PY = r"C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe"
GATE = r"C:\users\derek\hunter-knotts\.claude\hooks\corrections-gate.py"
NS = r"C:\users\derek\hunter-knotts\NEXT_SESSION.md"
print("NEXT_SESSION.md mtime:", datetime.fromtimestamp(os.path.getmtime(NS)).isoformat())

def entry(text, epoch):
    return json.dumps({"type":"user","timestamp":datetime.fromtimestamp(epoch,timezone.utc).isoformat().replace("+00:00","Z"),
                       "message":{"role":"user","content":text}})

LONG = ("You closed 98 and 99 off four bands read with no control cards and the second reader's "
        "verbatim disagreement on the date is still sitting in the reading file. That is not what I "
        "agreed to. Go back, offer a control card from the same page for every band you kept, and "
        "re-run the verifier before you touch the chart again. I do not want PROBABLE dressed up as "
        "CONFIRMED anywhere in the record, and I want the maiden-surname line marked not established "
        "on the public page as well as in the ledger.")
SHORTQ = "Where did we leave off?"
NO = "No."
now = time.time()

def run(name, msgs):
    p = os.path.abspath(name + ".jsonl")
    with open(p, "w", encoding="utf-8") as f:
        for t, e in msgs: f.write(entry(t, e) + "\n")
    r = subprocess.run([PY, GATE], input=json.dumps({"session_id":"x","transcript_path":p}),
                       capture_output=True, text=True)
    verdict = "BLOCKS" if r.returncode == 2 else "PASSES (silently allows stop)"
    print(f"\n[{name}] rc={r.returncode} -> {verdict}")
    if r.stdout.strip(): print("   stdout:", r.stdout.strip()[:160])
    if r.stderr.strip(): print("   stderr:", r.stderr.strip()[:160])

run("S1_shortq_opener_plus_one_real_correction", [(SHORTQ, now-3600), (LONG, now-60)])
run("S2_long_opener_plus_bare_No",               [(LONG, now-3600), (NO, now-60)])
run("S3_long_opener_plus_short_q_correction",    [(LONG, now-3600),
     ("Why are you still using Randolph County when the certificate says Wayne? Fix E0332.", now-60)])
run("S4_control_two_long_corrections",           [(LONG, now-3600), (LONG+" And redo the index.", now-60)])
run("S5_shortq_opener_plus_No_only",             [(SHORTQ, now-3600), (NO, now-60)])
