# -*- coding: utf-8 -*-
"""For each revision whose gate fired, find WHAT tripped it and WHERE, printing no values."""
import os, sys, types, json, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT=r"C:\users\derek\hunter-knotts"; H=os.path.join(ROOT,"scratch","_c20_skeptic","hist")
def load(h):
    src=open(os.path.join(H,h+".py"),encoding="utf-8").read()
    mod=types.ModuleType("dch"); mod.__file__=os.path.join(ROOT,"tools","_hist_probe.py"); mod.__name__="dch"
    exec(compile(src,mod.__file__,"exec"),mod.__dict__)
    return mod
for h in ("76894968","ac7f78f8","00e86c69"):
    full=[f[:-3] for f in os.listdir(H) if f.startswith(h)][0]
    m=load(full)
    cap={}
    m.assert_privacy=lambda b,must_not_appear=(),c=cap: (c.update(b=b,n=set(must_not_appear)), b)[1]
    try: m.build()
    except Exception as e: print(h,"build error",type(e).__name__,e); continue
    b=cap.get("b"); names={str(n).strip() for n in cap.get("n",()) if len(str(n).strip())>=3}
    s=json.dumps(b,ensure_ascii=False)
    print(f"--- {h} ---")
    print("   literal word 'eKit' in blob:", "eKit" in s, "| literal '@':", "@" in s, "| literal '_ekit':", "_ekit" in s)
    print("   REAL email VALUE present  :", bool(re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", s)))
    print("   REAL padded-b64 (eKit) VALUE present:", bool(re.search(r"[A-Za-z0-9+/]{14,}={1,2}", s)))
    print("   REAL kit number B#######  :", bool(re.search(r"\bB\d{7}\b", s)))
    if names:
        bad=[n for n in names if n not in m.PUBLISHED_NAMES and re.search(r"\b"+re.escape(n)+r"\b",s)]
        print("   guarded unpublished surnames present in blob:", len(bad))
        for n in bad:
            where=[k for k,v in b.items() if re.search(r"\b"+re.escape(n)+r"\b",json.dumps(v,ensure_ascii=False))]
            sj=b.get("surname_join") or {}
            sub=[k for k,v in sj.items() if re.search(r"\b"+re.escape(n)+r"\b",json.dumps(v,ensure_ascii=False))] if isinstance(sj,dict) else []
            print("      one surname (withheld) appears in top-level fields:", where, "| surname_join subfields:", sub)
    else:
        print("   (this revision's gate took no must_not_appear list)")
