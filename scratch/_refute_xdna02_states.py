#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Measure the ACTUAL three states of X-DNA-02's lastName clause.

Runs the reviewer's own failure scenario end-to-end against the CURRENT
tools/dna_crosscheck.py: copy record/ to a scratch dir, change only the
note's casing ('400 cM ' -> '400 CM '), point the module's REC at the copy,
call build(), and print the X-DNA-02 file_says clause verbatim.

READ-ONLY with respect to record/: it copies, never writes back.
"""
import importlib.util, json, os, re, shutil, sys, tempfile

ROOT = r"C:\users\derek\hunter-knotts"
SRC_REC = os.path.join(ROOT, "record")
TOOL = os.path.join(ROOT, "tools", "dna_crosscheck.py")

CLAUSE = re.compile(r"and its lastName (.*?)NO row in the file is 400 cM", re.S)


def load_fresh():
    spec = importlib.util.spec_from_file_location("dnax_%d" % len(sys.modules), TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(rec_dir, label):
    mod = load_fresh()
    mod.REC = rec_dir                      # point the tool at the mutated copy
    out = mod.build()
    c = [x for x in out["conflicts"] if x["id"] == "X-DNA-02"][0]
    m = CLAUSE.search(c["file_says"])
    clause = m.group(1).strip() if m else "<clause regex did not match>"
    where = c["record_says"]["where"]
    print("=" * 78)
    print(label)
    print("-" * 78)
    print("  where      :", where[:150])
    print("  lastName ->:", clause)
    return clause, where


def mutate(dst, old, new):
    n = 0
    for fn in ("persons.json", "persons_joined.json", "prose.json"):
        p = os.path.join(dst, fn)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            t = fh.read()
        if old in t:
            n += t.count(old)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t.replace(old, new))
    return n


tmp = tempfile.mkdtemp(prefix="_refute_xdna02_")
try:
    # ---- STATE A: baseline, unmodified record/ -----------------------------
    base_clause, _ = run(SRC_REC, "STATE A  baseline (unmodified record/)")

    # ---- STATE B: the reviewer's mutation - note casing only ---------------
    dst = os.path.join(tmp, "record_caseflip")
    shutil.copytree(SRC_REC, dst)
    n = mutate(dst, "400 cM ", "400 CM ")
    print("\n[casing mutation applied to %d occurrence(s) of '400 cM '] \n" % n)
    miss_clause, miss_where = run(dst, "STATE B  note NOT LOCATED (casing flipped, per the claim)")

    # ---- STATE C: note present, but surname changed to a non-match ---------
    dst2 = os.path.join(tmp, "record_othersurname")
    shutil.copytree(SRC_REC, dst2)
    n2 = mutate(dst2, "400 cM Barrett match", "400 cM Zzyzxson match")
    print("\n[surname mutation applied to %d occurrence(s)]\n" % n2)
    mism_clause, _ = run(dst2, "STATE C  note LOCATED, surname does not match top row")

    # ---- VERDICT -----------------------------------------------------------
    print("=" * 78)
    print("VERDICT")
    print("-" * 78)
    claimed = "is NOT the surname that note names"
    print("  A (match)        startswith 'IS the surname' :", base_clause.startswith("IS the surname"))
    print("  B (never found)  contains claimed mismatch   :", claimed in miss_clause)
    print("  B (never found)  says 'could NOT be compared':", "could NOT be compared" in miss_clause)
    print("  B where-field flags NOT LOCATED              :", "NOT LOCATED" in miss_where)
    print("  C (real mismatch) contains claimed mismatch  :", claimed in mism_clause)
    print()
    distinct = len({base_clause, miss_clause, mism_clause})
    print("  DISTINCT clause texts across the 3 states    :", distinct, "of 3")
    print()
    if claimed in miss_clause:
        print("  >>> CLAIM CONFIRMED: a MISS printed as an affirmative mismatch.")
    else:
        print("  >>> CLAIM REFUTED: a MISS prints its own third state, not a mismatch.")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
