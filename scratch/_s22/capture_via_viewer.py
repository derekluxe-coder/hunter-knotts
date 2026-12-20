"""Wrapper around scratch/anc_capture.py that ATTACHES TO THE VIEWER TAB FIRST.

anc_capture.py calls browser_worker directly, and browser_worker's default
connection grabs page target 0 - which on this machine is a Transkribus settings
tab. Run unwrapped it would read the wrong tab's performance entries, find no
descriptor, and report "viewer not loaded" about a viewer that is loaded fine.
That is the "a check pointed at the wrong thing reports absence" failure the
operating file records twice; this wrapper removes the chance of it.

usage: python scratch/_s22/capture_via_viewer.py <outname>
"""
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import browser_worker as bw  # noqa: E402

attached = bw.connect_to("ancestry.com/imageviewer")
if not attached:
    print("NO VIEWER TAB OPEN - refusing to capture rather than capturing the wrong tab.")
    sys.exit(2)
print("attached to viewer:", attached[:170])

sys.argv = [os.path.join(ROOT, "scratch", "anc_capture.py")] + sys.argv[1:]
runpy.run_path(os.path.join(ROOT, "scratch", "anc_capture.py"), run_name="__main__")
