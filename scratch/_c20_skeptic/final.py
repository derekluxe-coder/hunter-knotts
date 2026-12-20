# -*- coding: utf-8 -*-
import os, sys, types, json, re, importlib.util
sys.stdout.reconfigure(encoding="utf-8")
ROOT=r"C:\users\derek\hunter-knotts"; H=os.path.join(ROOT,"scratch","_c20_skeptic","hist")
spec=importlib.util.spec_from_file_location("dc",os.path.join(ROOT,"tools","dna_crosscheck.py"))
dc=importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)
# 1. today's gate, run over the LEAKY revision's blob
full=[f[:-3] for f in os.listdir(H) if f.startswith("76894968")][0]
mod=types.ModuleType("dch"); mod.__file__=os.path.join(ROOT,"tools","_hist_probe.py"); mod.__name__="dch"
exec(compile(open(os.path.join(H,full+".py"),encoding="utf-8").read(),mod.__file__,"exec"),mod.__dict__)
cap={}; mod.assert_privacy=lambda b,must_not_appear=(),c=cap:(c.update(b=b),b)[1]
mod.build()
try:
    dc.assert_privacy(cap["b"]); print("TODAY'S gate on rev 76894968 blob: SILENT (bad)")
except SystemExit as e:
    print("TODAY'S gate on rev 76894968 blob ->", re.sub(r"\(.*", "(...)", str(e)))
# 2. denominators: what the report's prose says the gate guards vs what it guards
cap2={}; real=dc.assert_privacy
dc.assert_privacy=lambda b,must_not_appear=(),c=cap2:(c.update(n=set(must_not_appear),b=b),real(b,must_not_appear))[1]
dc.build()
rows,meta=dc.load_matches() if hasattr(dc,"load_matches") else (None,None)
print("guarded lastName strings:", len({str(n).strip() for n in cap2["n"] if len(str(n).strip())>=3}))
