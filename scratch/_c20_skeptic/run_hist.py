# -*- coding: utf-8 -*-
"""Execute every committed revision of the tool under its own privacy gate.
Prints revision, date, and whether the gate fired. Never prints a name."""
import os, sys, types, subprocess, traceback, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT=r"C:\users\derek\hunter-knotts"
H=os.path.join(ROOT,"scratch","_c20_skeptic","hist")
log=subprocess.run(["git","log","--format=%H|%ad|%s","--date=format:%m-%d %H:%M","--","tools/dna_crosscheck.py"],
                   cwd=ROOT,capture_output=True,text=True).stdout.strip().split("\n")
log=list(reversed(log))
for line in log:
    h,d,subj=line.split("|",2)
    src=open(os.path.join(H,h+".py"),encoding="utf-8").read()
    mod=types.ModuleType("dch"); mod.__file__=os.path.join(ROOT,"tools","_hist_probe.py"); mod.__name__="dch"
    verdict=""
    try:
        exec(compile(src,mod.__file__,"exec"),mod.__dict__)
        mod.build()
        verdict="built clean (gate silent)"
    except SystemExit as e:
        m=str(e)
        verdict=("GATE FIRED: "+m[:60]) if "PRIVACY GATE" in m else ("SystemExit: "+m[:60])
    except Exception as e:
        verdict="ERROR "+type(e).__name__+": "+str(e)[:60]
    print(f"{h[:8]} {d}  {verdict}")
