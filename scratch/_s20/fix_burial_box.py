"""Correct E0332-burial's box to the region the readers were ACTUALLY shown.

tools/reading_engine.py pads every region and records the padded region in
runs.json, but it does NOT clamp that record to the image. On this band the
padding ran 139 px past the bottom of a 3271 px page, so runs.json records
h=1020 while the crop delivered to both readers was h=881. A reading that
copies the recorded region therefore cites 139 rows of pixels that no reader
ever saw - the same class of defect as a citation pointing at the wrong image.

Measured, not inferred: the delivered t1.jpg is 3790x1762 at scale 2, i.e.
1895x881 native (scratch/_s20/verify_boxes.py).
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

W, H = 3991, 3271
X, Y, WID, HGT = 1420, 2390, 1895, 881          # region ACTUALLY delivered
CORRECT = [X / W, Y / H, (X + WID) / W, (Y + HGT) / H]

path = "record/readings.json"
data = json.loads(open(path, encoding="utf-8").read())
rows = data["readings"] if isinstance(data, dict) else data

row = next((r for r in rows if r.get("reading_id") == "E0332-burial"), None)
if row is None:
    raise SystemExit("REFUSED: E0332-burial not found")

before = row["box_fractional"]
if before[3] <= 1.0:
    raise SystemExit("REFUSED: box already inside the page (%r) - nothing to correct" % before)

row["box_fractional"] = CORRECT
row["note"] += (
    " *** BOX CORRECTED IN THE SAME SESSION IT WAS WRITTEN. The region first "
    "recorded here was copied from runs.json as [1420,2390,1895,1020], which "
    "is what the engine logged, and its lower edge falls 139 px BELOW the "
    "bottom of a 3271 px page - so it cited pixels no reader was shown. The "
    "engine pads every crop by 35%% of the short side and records the padded "
    "region WITHOUT clamping it to the image; the crop itself is clamped. "
    "Measured from the delivered artifact rather than from the request: both "
    "readers received 3790x1762 at scale 2, i.e. [1420,2390,1895,881]. That "
    "is now the recorded box. THE ENGINE DEFECT IS REAL AND IS LOGGED "
    "SEPARATELY - any earlier reading whose padded region ran off any edge "
    "carries the same overstatement.")

write_atomic(path, data, indent=1)
print("E0332-burial box corrected")
print("  before: %r" % (before,))
print("  after : %r" % (CORRECT,))
