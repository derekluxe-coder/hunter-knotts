"""ONE FamilySearch navigation per invocation. Lane A, human pace, rule 6.

No loop, no crawl, no queue: the orchestrator runs this, reads the result,
thinks, and decides the next URL by hand. That is what "human-paced reading"
means, and it is the only way this project is allowed to touch Derek's paid
logins.

17 Sep: the first version read the DOM too early and got 340 chars of skeleton
placeholders while the screenshot showed 284 real results -- the picture
disagreed with the metric and the picture was right again. So this now WAITS
for the result text to stop growing before it reads. Waiting is not crawling:
still one navigation per invocation.

    tools\\venv\\Scripts\\python.exe scratch\\_s18\\fs_one.py <shotname> "<url>" [chars]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import browser_worker as BW  # noqa: E402

name = sys.argv[1]
url = sys.argv[2]
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 14000


def body(lim):
    got = BW.read_text("body", limit=lim)
    return got.get("text", "") if isinstance(got, dict) else (got or "")


BW.navigate(url, wait=10.0)

# settle: read until two consecutive reads agree, or 40s
prev, txt, stable = -1, "", 0
for _ in range(20):
    time.sleep(2.0)
    txt = body(limit)
    if len(txt) == prev and len(txt) > 400:
        stable += 1
        if stable >= 2:
            break
    else:
        stable = 0
    prev = len(txt)

print("LOCATION:", BW.evaluate("location.href"))
host = BW.evaluate("location.host") or ""
if "ident.familysearch.org" in host:
    print("!! REDIRECTED TO LOGIN - Lane A is closed, stop and report")
    sys.exit(2)
print("CHARS:", len(txt), "| settled:", stable >= 2)
print("SHOT:", BW.screenshot(name))
print("=" * 70)
print(txt)
