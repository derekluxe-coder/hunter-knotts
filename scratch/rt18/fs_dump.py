# -*- coding: utf-8 -*-
"""fs_dump.py <url> [wait_s] [chars] - navigate the research browser and dump body text.
Read-only: navigates and reads. Nothing captured, nothing written to record/."""
import sys, time
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
url = sys.argv[1]
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 12.0
chars = int(sys.argv[3]) if len(sys.argv) > 3 else 8000
bw.navigate(url, wait=8.0)
time.sleep(wait)
print("URL :", bw.evaluate("location.href"))
print("TITLE:", bw.evaluate("document.title"))
t = bw.read_text("body", chars)
if isinstance(t, dict):
    t = t.get("text", "")
print("--- body ---")
print(str(t)[:chars])
