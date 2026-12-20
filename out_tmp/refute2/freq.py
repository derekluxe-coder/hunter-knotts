import glob, importlib.util, json, os
spec=importlib.util.spec_from_file_location("cg", r"C:\users\derek\hunter-knotts\.claude\hooks\corrections-gate.py")
cg=importlib.util.module_from_spec(spec); spec.loader.exec_module(cg)
def msgs(path):
    out=[]
    for line in open(path,encoding="utf-8",errors="replace"):
        try: d=json.loads(line)
        except ValueError: continue
        if d.get("type")!="user": continue
        m=d.get("message") or {}
        if m.get("role")!="user" or d.get("isMeta"): continue
        c=m.get("content")
        if isinstance(c,list) and any(isinstance(b,dict) and b.get("type")=="tool_result" for b in c): continue
        t=c if isinstance(c,str) else (" ".join(b.get("text","") for b in c if isinstance(b,dict) and b.get("type")=="text") if isinstance(c,list) else "")
        if not t.strip(): continue
        if any(k in t for k in cg.NOISE_MARKERS): continue
        out.append(" ".join(t.split()))
    return out
D=r"C:\Users\derek\.claude\projects\C--Users-derek-hunter-knotts"
n_shortq=0; tot=0
for p in sorted(glob.glob(os.path.join(D,"*.jsonl")), key=os.path.getmtime):
    ms=msgs(p)
    if not ms: continue
    tot+=1
    op=ms[0]; filt = not cg.is_corrective(op)
    if filt: n_shortq+=1
    print(f"{'FILTERED' if filt else '   counts':>9} len={len(op):>5} q={'?' in op} n_msgs={len(ms):>2} | {op[:78]}")
print(f"\nsessions with human msgs: {tot}; openers filtered by is_corrective: {n_shortq}")
