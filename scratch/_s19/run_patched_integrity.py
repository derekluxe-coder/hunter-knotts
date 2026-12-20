#!/usr/bin/env python3
"""Run the PATCHED integrity.py end to end against the LIVE record, without
installing the patch: pre-load the patched check as `check_reader_policy` in
sys.modules so integrity's own `import check_reader_policy` finds it first.
READ-ONLY (integrity.py writes nothing).
"""
import importlib.util, os, runpy, sys

ROOT = r"C:/users/derek/hunter-knotts"
P = os.path.join(ROOT, "scratch", "_s19", "patched")
os.environ["HK_ROOT"] = ROOT

spec = importlib.util.spec_from_file_location("check_reader_policy",
                                             os.path.join(P, "check_reader_policy.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
sys.modules["check_reader_policy"] = m
assert hasattr(m, "unjudged")

try:
    runpy.run_path(os.path.join(P, "integrity.py"), run_name="__main__")
except SystemExit as e:
    print(f"[patched integrity.py exit code: {e.code}]")
