# -*- coding: utf-8 -*-
import sys, os, re
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT,"scratch","dna")); sys.path.insert(0, os.path.join(ROOT,"tools"))
import placement_new_cousins as P
found=[]
def gate(text, forbidden_values, allow_tokens):
    present=set(t.lower() for t in re.findall(r"[A-Za-z0-9]+", text))
    for v in forbidden_values:
        parts=[p for p in re.findall(r"[A-Za-z0-9]+", str(v or "").lower()) if len(p)>=3]
        if not parts or all(p in allow_tokens for p in parts) or not all(p in present for p in parts): continue
        if len(parts)==1: found.append(v)
        elif re.search(r"[^A-Za-z0-9]+".join(re.escape(p) for p in parts), text, re.I): found.append(v)
    return len(forbidden_values)
P.gate=gate
P.main()
print("LEAKS:", sorted(set(map(str,found))))
