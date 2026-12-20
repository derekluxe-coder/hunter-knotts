import os, shutil, json
ROOT = os.path.abspath(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = r"C:\users\derek\hunter-knotts"
T = os.path.join(ROOT, "scratch", "_gc_probe")
os.makedirs(os.path.join(T, "record"), exist_ok=True)
os.makedirs(os.path.join(T, "tools"), exist_ok=True)
for f in ("conclude.py", "queue_ledger.py", "atomic_json.py"):
    shutil.copy(os.path.join(ROOT, "tools", f), os.path.join(T, "tools", f))
for f in ("sources.json", "events.json", "negatives.json", "identities.json"):
    shutil.copy(os.path.join(ROOT, "record", f), os.path.join(T, "record", f))
print(sorted(os.listdir(os.path.join(T, "tools"))))
print(sorted(os.listdir(os.path.join(T, "record"))))
