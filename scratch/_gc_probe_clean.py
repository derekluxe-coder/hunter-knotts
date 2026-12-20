"""Remove ONLY the throwaway sandbox this probe created (2.4 GB of accidental
venv/browser-profile copies). Refuses to touch anything outside it."""
import os, shutil

T = os.path.abspath(r"C:\users\derek\hunter-knotts\scratch\_gc_probe")
assert T.replace("\\", "/").endswith("hunter-knotts/scratch/_gc_probe"), T
assert os.path.isdir(T)
shutil.rmtree(T, ignore_errors=True)
print("removed", T, "exists now:", os.path.exists(T))
