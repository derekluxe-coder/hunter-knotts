# -*- coding: utf-8 -*-
"""Does the REAL output survive an independent, case-insensitive version of the gate?
Prints counts and booleans only - never a name."""
import importlib.util, json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
spec = importlib.util.spec_from_file_location("dc", os.path.join(ROOT, "tools", "dna_crosscheck.py"))
dc = importlib.util.module_from_spec(spec); spec.loader.exec_module(dc)

captured = {}
real_gate = dc.assert_privacy
def spy(blob, must_not_appear=()):
    captured["blob"] = blob; captured["names"] = set(must_not_appear)
    return real_gate(blob, must_not_appear)   # still run the real gate
dc.assert_privacy = spy
out = dc.build()
names = {str(n).strip() for n in captured["names"] if len(str(n).strip()) >= 3}
print("sensitive surnames the tool guards (count only):", len(names))
print("real build passed the real gate:", True)

s_full = json.dumps(out, ensure_ascii=False)
def hits(text, flags=0):
    return sorted({len(re.findall(r"\b"+re.escape(n)+r"\b", text, flags)) for n in names if re.search(r"\b"+re.escape(n)+r"\b", text, flags)}) , sum(1 for n in names if re.search(r"\b"+re.escape(n)+r"\b", text, flags))
_, n_exact = hits(s_full)
_, n_ci    = hits(s_full, re.I)
print("JSON blob: sensitive surnames present EXACT-case :", n_exact)
print("JSON blob: sensitive surnames present ANY-case   :", n_ci)

md = os.path.join(ROOT, "scratch", "dna", "DNA_CROSSCHECK_17SEP.md")
t = open(md, encoding="utf-8").read()
_, m_exact = hits(t); _, m_ci = hits(t, re.I)
print("rendered .md : sensitive surnames EXACT-case :", m_exact)
print("rendered .md : sensitive surnames ANY-case   :", m_ci)

# where the any-case hits land, by top-level key, without naming anything
for k, v in out.items():
    sv = json.dumps(v, ensure_ascii=False)
    c = sum(1 for n in names if re.search(r"\b"+re.escape(n)+r"\b", sv, re.I))
    ce = sum(1 for n in names if re.search(r"\b"+re.escape(n)+r"\b", sv))
    if c: print(f"   any-case hits inside out[{k!r}]: {c} distinct name(s) (exact-case: {ce})")
print("make_report.py calls assert_privacy:",
      "assert_privacy" in open(os.path.join(ROOT,"scratch","dna","make_report.py"),encoding="utf-8").read())
