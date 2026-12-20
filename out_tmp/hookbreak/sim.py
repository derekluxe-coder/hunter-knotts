import importlib.util, io, json, os, sys, tempfile, pathlib, time
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
ck = load("ck", r"C:\users\derek\hunter-knotts\.claude\hooks\checkpoint.py")

# faithful fake repo so nothing touches the live tree
root = pathlib.Path(tempfile.mkdtemp(prefix="fakeroot_"))
(root/"NEXT_SESSION.md").write_text("fresh reasoning the orchestrator is about to explain")
(root/"scratch"/"mcp_crops").mkdir(parents=True)
ck.PROJECT_ROOT = root
ck.STATE_DIR = pathlib.Path(tempfile.mkdtemp())
banked = []
ck.bank = lambda paths: (banked.append(sorted(paths)), "deadbee")[1]

payload = {"tool_name":"Edit","tool_input":{"file_path":str(root/"NEXT_SESSION.md")}}
for cwd_label, cwd in (("project root", root), ("scratch/mcp_crops (63 real turns)", root/"scratch"/"mcp_crops")):
    banked.clear(); ck.STATE_DIR = pathlib.Path(tempfile.mkdtemp())
    os.chdir(cwd)
    sys.stdin = type("S",(),{"buffer":io.BytesIO(json.dumps(payload).encode())})()
    err = io.StringIO(); old = sys.stderr; sys.stderr = err
    ck.main(); sys.stderr = old
    print(f"cwd={cwd_label}:")
    print(f"   reasoned_hold -> {ck.reasoned_hold('NEXT_SESSION.md')}")
    print(f"   committed     -> {banked if banked else 'nothing (held for reasoned commit)'}")
    print(f"   hook stderr   -> {err.getvalue().strip() or '(silent)'}")
os.chdir(r"C:\users\derek\hunter-knotts")

# mtime-reset amplification: does an actively-edited file ever leave the hold?
os.chdir(root)
print("\nmtime-reset check: edit every 10 min for 60 min (grace 15 min)")
for i in range(6):
    (root/"NEXT_SESSION.md").write_text("edit %d" % i)   # resets mtime
    print(f"   t+{i*10:>2}min  held={ck.reasoned_hold('NEXT_SESSION.md')}")
os.chdir(r"C:\users\derek\hunter-knotts")
