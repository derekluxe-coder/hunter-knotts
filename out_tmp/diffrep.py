import os, sys, json, re, importlib.util
ROOT = r"C:\users\derek\hunter-knotts"
os.chdir(ROOT)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

orig = load(os.path.join(ROOT, "out_tmp", "dc_orig.py"), "dc_orig")   # 7c41204, hardcoded surname
prev = load(os.path.join(ROOT, "out_tmp", "dc_prev.py"), "dc_prev")   # 80735f0, regex + broken lastName
cur  = load(os.path.join(ROOT, "tools", "dna_crosscheck.py"), "dc_cur")  # a000e15, HEAD

def j(m):
    return json.dumps(m.build(), ensure_ascii=False, indent=1, sort_keys=True).splitlines()

a, b, c = j(orig), j(prev), j(cur)
import difflib
def show(x, y, la, lb):
    d = [l for l in difflib.unified_diff(x, y, la, lb, n=0, lineterm="")]
    d = [re.sub(r"(?i)barrett", "<SURNAME>", l) for l in d]
    print("\n".join(d) if d else f"NO DIFFERENCE between {la} and {lb}")
    print("." * 70)

show(a, b, "7c41204 (hardcoded)", "80735f0 (regex, buggy top_keys)")
show(b, c, "80735f0", "a000e15 (HEAD)")
show(a, c, "7c41204 (hardcoded)", "a000e15 (HEAD)")
