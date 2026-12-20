# -*- coding: utf-8 -*-
import importlib.util, json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
spec = importlib.util.spec_from_file_location("dc", os.path.join(ROOT,"tools","dna_crosscheck.py"))
dc = importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)
cap={}; real=dc.assert_privacy
dc.assert_privacy=lambda b,must_not_appear=(): (cap.update(n=set(must_not_appear),b=b), real(b,must_not_appear))[1]
dc.build(); blob=cap["b"]; guarded=[str(n).strip() for n in cap["n"] if len(str(n).strip())>=3]

scoped=json.loads(json.dumps(blob,ensure_ascii=False))
scoped.pop("normalisation",None)
scoped["surname_join"].pop("unrecorded_near_variants_NOT_folded",None)
scoped["surname_join"].pop("rule",None)
s_all=json.dumps(blob,ensure_ascii=False); s_sc=json.dumps(scoped,ensure_ascii=False)
md=open(os.path.join(ROOT,"scratch","dna","DNA_CROSSCHECK_17SEP.md"),encoding="utf-8").read()
src=open(os.path.join(ROOT,"tools","dna_crosscheck.py"),encoding="utf-8").read()
def w(n,t,ci=False): return bool(re.search(r"\b"+re.escape(n)+r"\b",t,re.I if ci else 0))
rows=[]
for n in guarded:
    rows.append(dict(exempt=n in dc.PUBLISHED_NAMES, in_full=w(n,s_all), in_scoped=w(n,s_sc),
                     in_md=w(n,md), in_md_ci=w(n,md,True), in_src=w(n,src)))
def c(**kw): return sum(1 for r in rows if all(r[k]==v for k,v in kw.items()))
print("guarded surnames total:", len(rows))
print("  exempt via PUBLISHED_NAMES        :", c(exempt=True))
print("  NOT exempt                        :", c(exempt=False))
print("NOT-exempt and printed in JSON output          :", c(exempt=False,in_full=True))
print("NOT-exempt, printed, but INVISIBLE to name test:", c(exempt=False,in_full=True,in_scoped=False))
print("NOT-exempt and printed in the rendered .md     :", c(exempt=False,in_md=True))
print("NOT-exempt, appears in rendered .md ANY case   :", c(exempt=False,in_md_ci=True))
print("exempt names printed in the rendered .md       :", c(exempt=True,in_md=True))
print("NOT-exempt and present in the tool SOURCE      :", c(exempt=False,in_src=True))
