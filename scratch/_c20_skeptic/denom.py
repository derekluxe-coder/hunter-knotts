# -*- coding: utf-8 -*-
import importlib.util, os, sys, re, json
sys.stdout.reconfigure(encoding="utf-8")
ROOT=r"C:\users\derek\hunter-knotts"
spec=importlib.util.spec_from_file_location("dc",os.path.join(ROOT,"tools","dna_crosscheck.py"))
dc=importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)
rows,meta=dc.load_matches()
y_pub=[r for r in rows if r.get("yDnaHaplogroup")]
mt_pub=[r for r in rows if r.get("mtDnaHaplogroup")]
y_sry=[r for r in rows if "SRY" in str(r.get("yDnaHaplogroup") or "").upper()]
mt_h13=[r for r in rows if re.match(r"^H13(?![0-9])", str(r.get("mtDnaHaplogroup") or ""))]
xm=[r for r in rows if r.get("isXMatch")]
print("rows publishing a Y haplogroup :", len(y_pub), " of which guarded by the gate:", len(y_sry))
print("rows publishing an mt haplogroup:", len(mt_pub), " of which guarded by the gate:", len(mt_h13))
print("X matches                       :", len(xm), " guarded:", len(xm))
print("total rows whose lastName is guarded:", len(y_sry)+len(mt_h13)+len(xm)+1,
      "(report prose says 'the lastName of any Y/mt/X row')")
