import io
p = r"C:\users\derek\hunter-knotts\scratch\_gedverify\_cf_nomw\build_instr.py"
L = io.open(p, encoding="utf-8").read().split("\n")
assert L[335].strip().startswith("_mw = re.search"), L[335]
L[335] = "                _mw = None   # COUNTERFACTUAL: masculine word list removed"
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("nomw patch ok ->", L[335].strip())
