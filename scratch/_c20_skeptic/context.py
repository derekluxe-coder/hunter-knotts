# -*- coding: utf-8 -*-
"""Redacted context of what tripped the gate. Surnames replaced by [SURNAME]; kit by [KIT]."""
import os, sys, types, json, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT=r"C:\users\derek\hunter-knotts"; H=os.path.join(ROOT,"scratch","_c20_skeptic","hist")
def load(h):
    full=[f[:-3] for f in os.listdir(H) if f.startswith(h)][0]
    src=open(os.path.join(H,full+".py"),encoding="utf-8").read()
    mod=types.ModuleType("dch"); mod.__file__=os.path.join(ROOT,"tools","_hist_probe.py"); mod.__name__="dch"
    exec(compile(src,mod.__file__,"exec"),mod.__dict__); return mod
def spy(m):
    cap={}
    m.assert_privacy=lambda b,must_not_appear=(),c=cap:(c.update(b=b,n=set(must_not_appear)),b)[1]
    m.build(); return cap

m=load("76894968"); cap=spy(m); b=cap["b"]
print("=== 76894968: where a real kit number (B#######) sat in the OUTPUT ===")
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,path+"."+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from walk(v,path+f"[{i}]")
    elif isinstance(o,str): yield path,o
for p,v in walk(b):
    if re.search(r"\bB\d{7}\b",v):
        print("   field:",p)
        red=re.sub(r"\bB\d{7}\b","[KIT-REDACTED]",v)
        print("   text :",red[:300].replace("\n"," "))

m2=load("ac7f78f8"); cap2=spy(m2); b2=cap2["b"]
names={str(n).strip() for n in cap2["n"] if len(str(n).strip())>=3 and str(n).strip() not in m2.PUBLISHED_NAMES}
print("\n=== ac7f78f8: the leads prose that named a guarded living match (surname redacted) ===")
for p,v in walk(b2.get("leads")):
    for n in names:
        if re.search(r"\b"+re.escape(n)+r"\b",v):
            print("   field: leads"+p)
            print("   text :", re.sub(r"\b"+re.escape(n)+r"\b","[SURNAME-REDACTED]",v)[:600].replace("\n"," "))
            break
print("\n=== ac7f78f8: which row-class is that guarded surname drawn from? (counts only) ===")
