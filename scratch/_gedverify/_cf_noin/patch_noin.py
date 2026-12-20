import io
p = r"C:\users\derek\hunter-knotts\scratch\_gedverify\_cf_noin\build_instr.py"
L = io.open(p, encoding="utf-8").read().split("\n")
# lines 338-341 (1-indexed) are the try/except around the -in regex
assert L[337].strip() == "try:", L[337]
assert L[338].strip() == '_inw = re.search(_given + r"in\\b", _q)', L[338]
assert L[339].strip() == "except re.error:", L[339]
assert L[340].strip() == '_inw = None; _T["regex_error"] = True', L[340]
L[337:341] = ["                _inw = None   # COUNTERFACTUAL: -in clause deleted"]
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("noin patch ok")
