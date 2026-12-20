# -*- coding: utf-8 -*-
import importlib.util, json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT=r"C:\users\derek\hunter-knotts"
spec=importlib.util.spec_from_file_location("dc",os.path.join(ROOT,"tools","dna_crosscheck.py"))
dc=importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)
cap={}; real=dc.assert_privacy
dc.assert_privacy=lambda b,must_not_appear=(): (cap.update(n=set(must_not_appear),b=b), real(b,must_not_appear))[1]
blob=dc.build(); guarded=[str(n).strip() for n in cap["n"] if len(str(n).strip())>=3]
bad=[n for n in guarded if n not in dc.PUBLISHED_NAMES and re.search(r"\b"+re.escape(n)+r"\b",json.dumps(blob,ensure_ascii=False))]
print("unpublished guarded surnames actually printed:", len(bad))
for n in bad:
    print("  --- one such surname (withheld) ---")
    for field, val in (("normalisation", blob.get("normalisation")),
                       ("surname_join.rule", blob["surname_join"].get("rule")),
                       ("surname_join.unrecorded_near_variants_NOT_folded",
                        blob["surname_join"].get("unrecorded_near_variants_NOT_folded")),
                       ("surname_join.published_vs_mine", blob["surname_join"].get("published_vs_mine")),
                       ("surname_join.rows", blob["surname_join"].get("rows")),
                       ("conflicts", blob.get("conflicts")), ("leads", blob.get("leads")),
                       ("limits", blob.get("limits")), ("agreements", blob.get("agreements"))):
        if val is not None and re.search(r"\b"+re.escape(n)+r"\b", json.dumps(val,ensure_ascii=False)):
            print("     appears in blob field:", field)
    # which row class guards it, counts only
    rows=[("y_SRY", []), ]
    print("     in tool source at lines:",
          [i for i,l in enumerate(open(os.path.join(ROOT,"tools","dna_crosscheck.py"),encoding="utf-8"),1)
           if re.search(r"\b"+re.escape(n)+r"\b",l)])
    md=open(os.path.join(ROOT,"scratch","dna","DNA_CROSSCHECK_17SEP.md"),encoding="utf-8").read().split("\n")
    print("     in rendered .md at lines:",
          [i for i,l in enumerate(md,1) if re.search(r"\b"+re.escape(n)+r"\b",l)])
