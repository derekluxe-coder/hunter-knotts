import importlib.util,json,glob,os
spec=importlib.util.spec_from_file_location('cg','.claude/hooks/corrections-gate.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
files=glob.glob(os.path.expanduser('~/.claude/projects/C--Users-derek-hunter-knotts/**/*.jsonl'),recursive=True)
interactive=0; allm=[]
for p in files:
    msgs=[]
    for line in open(p,encoding='utf-8',errors='replace'):
        try: d=json.loads(line)
        except ValueError: continue
        if d.get("type")!="user": continue
        msg=d.get("message") or {}
        if msg.get("role")!="user" or d.get("isMeta"): continue
        c=msg.get("content")
        if isinstance(c,list) and any(isinstance(b,dict) and b.get("type")=="tool_result" for b in c): continue
        text=c if isinstance(c,str) else (" ".join(b.get("text","") for b in c if isinstance(b,dict) and b.get("type")=="text") if isinstance(c,list) else "")
        if not text.strip(): continue
        if any(x in text for x in m.NOISE_MARKERS): continue
        msgs.append(text)
    if len(msgs)>=3:
        interactive+=1; allm.extend(msgs[1:])
print("interactive sessions (>=3 human msgs):",interactive,"non-opener msgs:",len(allm))
skipped=[t for t in allm if not m.is_corrective(t)]
print("skipped:",len(skipped))
for t in skipped:
    s=" ".join(t.split()); print("  -",len(s),"|",s[:180])
caught=[t for t in allm if m.is_corrective(t) and len(" ".join(t.split()))<300]
print("short (<300) msgs still CAUGHT as corrective:",len(caught))
for t in caught[:12]:
    s=" ".join(t.split()); print("  +",len(s),"|",s[:150])
