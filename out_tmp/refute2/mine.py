import json, os, subprocess, time, importlib.util
from datetime import datetime, timezone
PY = r"C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe"
GATE = r"C:\users\derek\hunter-knotts\.claude\hooks\corrections-gate.py"
NS = r"C:\users\derek\hunter-knotts\NEXT_SESSION.md"
print("NEXT_SESSION.md mtime:", datetime.fromtimestamp(os.path.getmtime(NS)).isoformat(),
      " age_sec=", round(time.time()-os.path.getmtime(NS)))
now=time.time()
def e(text, ep):
    return json.dumps({"type":"user","timestamp":datetime.fromtimestamp(ep,timezone.utc).isoformat().replace("+00:00","Z"),
                       "message":{"role":"user","content":text}})
CORR=("You closed 98 and 99 off four bands read with no control cards and the second reader's verbatim "
      "disagreement on the date is still sitting in the reading file. That is not what I agreed to. Go back, "
      "offer a control card from the same page for every band you kept, and re-run the verifier before you "
      "touch the chart again. I do not want PROBABLE dressed up as CONFIRMED anywhere in the record.")
print("len(CORR)=",len(CORR))
cases={
 "A_shortq_opener+1corr": [("Where did we leave off?",now-3600),(CORR,now-60)],
 "B_longopener+1corr":    [("Pick up the 382 certificate work and finish the Sherry slots today, then deploy.",now-3600),(CORR,now-60)],
 "C_shortq_opener+2corr": [("Where did we leave off?",now-3600),(CORR,now-600),(CORR+" Also redo the index.",now-60)],
 "D_shortq_opener+1corr+shortq":[("Where did we leave off?",now-3600),(CORR,now-600),("Did you do it?",now-60)],
}
for name,msgs in cases.items():
    p=os.path.abspath("out_tmp/refute2/%s.jsonl"%name)
    open(p,"w",encoding="utf-8").write("\n".join(e(t,x) for t,x in msgs)+"\n")
    r=subprocess.run([PY,GATE],input=json.dumps({"session_id":"zz","transcript_path":p}),capture_output=True,text=True)
    print(f"{name:32s} rc={r.returncode} {'BLOCKS' if r.returncode==2 else 'ALLOWS'} stderr={r.stderr.strip()[:80]!r}")

# pre-change counterfactual: same transcripts, is_corrective disabled
spec=importlib.util.spec_from_file_location("cg",GATE); cg=importlib.util.module_from_spec(spec); spec.loader.exec_module(cg)
cg.is_corrective=lambda t: True
for name in cases:
    p=os.path.abspath("out_tmp/refute2/%s.jsonl"%name)
    print("pre-change count for",name,"=",cg.human_messages(p)[0])
