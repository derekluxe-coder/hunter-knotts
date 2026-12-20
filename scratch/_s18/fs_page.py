"""Open ONE FamilySearch ark in full-text view and dump its machine transcript.

The transcript is a LEAD, never a reading: this project's check Q refuses
machine output as evidence, exactly as it refuses an index entry. Its job here
is TARGETING -- it says which page of which book to capture and send down the
blind two-reader path, so no reader vote is spent on the wrong image.

One navigation per invocation. Lane A, human pace, rule 6.

    tools\\venv\\Scripts\\python.exe scratch\\_s18\\fs_page.py <shot> "<ark-or-url>"
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import browser_worker as BW  # noqa: E402

name = sys.argv[1]
target = sys.argv[2]
url = target if target.startswith("http") else "https://www.familysearch.org" + target

BW.navigate(url, wait=12.0)

prev, txt, stable = -1, "", 0
for _ in range(22):
    time.sleep(2.0)
    got = BW.read_text("body", limit=60000)
    txt = got.get("text", "") if isinstance(got, dict) else (got or "")
    if len(txt) == prev and len(txt) > 800:
        stable += 1
        if stable >= 2:
            break
    else:
        stable = 0
    prev = len(txt)

print("LOCATION:", BW.evaluate("location.href"))
if "ident.familysearch.org" in (BW.evaluate("location.host") or ""):
    print("!! REDIRECTED TO LOGIN - stop and report")
    sys.exit(2)
print("CHARS:", len(txt), "| settled:", stable >= 2)
print("SHOT:", BW.screenshot(name))
print("=" * 72)
print(txt)
