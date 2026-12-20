"""Open one Ancestry image viewer, human pace, and report what landed.

usage: _open_viewer.py <url>
Prints the resolved location and the on-page text so the capture step is aimed
at a page that actually loaded, not at an assumption.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import browser_worker as BW  # noqa: E402

url = sys.argv[1]
print("navigating:", url[:130])
BW.navigate(url, wait=12.0)
time.sleep(8)          # the tile viewer loads asynchronously; give it room
print("landed:", BW.evaluate("location.href")[:160])
got = BW.read_text("body", limit=2500)
txt = got.get("text", "") if isinstance(got, dict) else (got or "")
print("\n--- page text (first 1200) ---")
print(txt[:1200])
print("\nshot:", BW.screenshot("viewer_open_17sep"))
