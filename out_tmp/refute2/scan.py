import glob, importlib.util, json, os, collections
spec = importlib.util.spec_from_file_location("cg", r"C:\users\derek\hunter-knotts\.claude\hooks\corrections-gate.py")
cg = importlib.util.module_from_spec(spec); spec.loader.exec_module(cg)

def msgs(path):
    """Return list of (text, ts) for real human messages BEFORE is_corrective."""
    out=[]
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try: d=json.loads(line)
            except ValueError: continue
            if d.get("type")!="user": continue
            m=d.get("message") or {}
            if m.get("role")!="user": continue
            if d.get("isMeta"): continue
            c=m.get("content")
            if isinstance(c,list) and any(isinstance(b,dict) and b.get("type")=="tool_result" for b in c): continue
            text = c if isinstance(c,str) else (" ".join(b.get("text","") for b in c if isinstance(b,dict) and b.get("type")=="text") if isinstance(c,list) else "")
            if not text.strip(): continue
            if any(mk in text for mk in cg.NOISE_MARKERS): continue
            out.append(text)
    return out

D = r"C:\Users\derek\.claude\projects\C--Users-derek-hunter-knotts"
files = sorted(glob.glob(os.path.join(D,"*.jsonl")), key=os.path.getmtime)
print("transcripts:", len(files))
stats = collections.Counter()
examples=[]
for p in files:
    try: pre = msgs(p)
    except OSError: continue
    if not pre: 
        stats["no_human_msgs_at_all"]+=1; continue
    post = [t for t in pre if cg.is_corrective(t)]
    # did the FIRST surviving-noise message (the opener candidate) get filtered by is_corrective?
    opener_filtered = not cg.is_corrective(pre[0])
    key = (len(pre), len(post), opener_filtered)
    stats[f"pre={len(pre)} post={len(post)} opener_filtered={opener_filtered}"]+=1
    if len(post)==1 and len(pre)>=2:
        examples.append((os.path.basename(p), len(pre), [t[:90].replace("\n"," ") for t in pre[:3]]))
for k,v in sorted(stats.items(), key=lambda kv:-kv[1])[:25]: print(f"  {v:4d}  {k}")
print("\n--- sessions where post-filter count==1 (the claimed hole zone):", len(examples))
for e in examples[:12]: print(" ", e[0], "pre=",e[1]); [print("      >",x) for x in e[2]]
