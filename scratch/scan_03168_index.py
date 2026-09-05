"""Track G step 1: scan the 03168 surname-index frames (already fetched to
scratch/matricula/) for the BRUNNER entries. Scan tier = sonnet (bulk, rule
26c). One frame per engine ask; sequential (one at a time)."""
import subprocess, sys, os, glob

PY = r"tools\venv\Scripts\python.exe"
ENGINE = "tools/reading_engine.py"
CTRL = ("--control \"name=b;image=scratch/vision_test/engine/"
        "c025-wlh-1936-birth-cert__claude-opus__20260903_173055/c1.jpg;"
        "region=0,0,400,200;expect=B\" "
        "--control \"name=g;image=scratch/vision_test/engine/"
        "c025-wlh-1936-birth-cert__claude-opus__20260903_173055/c2.jpg;"
        "region=0,0,400,200;expect=Georgi\"")

FRAMES = sorted(glob.glob("scratch/matricula/03168_01_00*.jpg"))
print("frames:", [os.path.basename(f) for f in FRAMES])

for f in FRAMES:
    fid = os.path.basename(f).replace(".jpg", "").replace("03168_", "")
    cmd = (
        f'{PY} {ENGINE} ask --id tg-03168-index-{fid} '
        f'--image "{f}" --region 0,0,2200,3000 '
        f'--question "This is a page of the SURNAME INDEX of the Humprechtshausen family book '
        f'(ca.1720-1885), German Kurrent script. List every surname visible on this page in order, '
        f'with the page-number(s) written beside each surname. Then state whether any entry begins '
        f'B-r-u (Bru...) such as Brunner/Bruenner/Brunn. Mark unresolved letters [?]. '
        f'End with: FINAL CONTROLS as instructed." '
        f'{CTRL} --reader claude-sonnet'
    )
    print("=== scanning", fid)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=900)
    tail = (r.stdout or "").strip().split("\n")
    for line in tail[-3:]:
        print("   ", line[:200])
    sys.stdout.flush()
