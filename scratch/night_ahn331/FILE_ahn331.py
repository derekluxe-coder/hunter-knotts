"""JOB ZERO — file the ahn 331 mother link (Anna Baeulein) for Dorothea Bruenner.
Run ONLY when night_owner reports QUIET. Backup first, minimal edit, then the
pipeline decides. Acceptance: scorecard chart cards = 128."""
import json, os, shutil, subprocess, sys, time

ROOT = r"C:\Users\derek\hunter-knotts"
os.chdir(ROOT)

# 0. gate
gate = subprocess.run([sys.executable, "tools/night_owner.py"], capture_output=True, text=True).stdout
if "QUIET" not in gate:
    print("GATE NOT QUIET — refusing. Run when the record session rests."); sys.exit(2)
print("gate: QUIET")

# 1. backups
stamp = time.strftime("%Y%m%d_%H%M%S")
bdir = f"scratch/night_ahn331/backups_{stamp}"
os.makedirs(bdir, exist_ok=True)
for f in ("record/persons.json", "record/idmap.json"):
    shutil.copy2(f, bdir)
print("backup:", bdir)

# 2. load
persons = json.load(open("record/persons.json", encoding="utf-8"))
plist = persons if isinstance(persons, list) else persons.get("persons", [])
idmap = json.load(open("record/idmap.json", encoding="utf-8"))
byl = idmap.setdefault("by_label", {})

def norm(s): return (s or "").strip().lower()

def mint(label):
    if label in byl: return byl[label]
    nxt = idmap.get("next")
    n = int(nxt[1:]) if isinstance(nxt, str) and nxt[1:].isdigit() else (max((int(v[1:]) for v in byl.values() if str(v).startswith("P") and v[1:].isdigit()), default=170) + 1)
    pid = f"P{n:04d}"
    byl[label] = pid
    idmap["next"] = f"P{n+1:04d}"
    return pid

caspar_id = mint("caspar brünner")
anna_id = mint("anna brünner, née bäulein")
print("minted/resolved:", caspar_id, anna_id)

changed = []
for p in plist:
    pid = p.get("id")
    nm = norm(p.get("name"))
    if nm == "caspar brünner" and pid is None:
        p["id"] = caspar_id; changed.append(f"{caspar_id} -> {p.get('name')}")
    if nm == "anna brünner, née bäulein" and pid is None:
        p["id"] = anna_id; changed.append(f"{anna_id} -> {p.get('name')}")
    if p.get("id") == "I90ADF00109":
        old = (p.get("father_id"), p.get("mother_id"))
        p["father_id"] = caspar_id
        p["mother_id"] = anna_id
        changed.append(f"I90ADF00109 father/mother: {old} -> ({caspar_id}, {anna_id})")

for c in changed: print("EDIT:", c)
if not any("I90ADF00109" in c for c in changed):
    print("DOROTHEA NOT FOUND — no edit made"); sys.exit(3)

# 3. write back (same shape as loaded)
json.dump(persons, open("record/persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(idmap, open("record/idmap.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 4. the pipeline is the judge
r = subprocess.run([sys.executable, "publish.py", "--deploy"], capture_output=True, text=True)
out = r.stdout + r.stderr
print(out[-3000:])
m = [l for l in out.splitlines() if "expected cards" in l or "chart carries" in l]
print("ACCEPTANCE (chart cards must be 128):", m if m else "NOT FOUND IN OUTPUT — inspect")
