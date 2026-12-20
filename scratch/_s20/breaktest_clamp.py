"""Break-test for the 18 Sep clamp fix in tools/reading_engine.py.

Deliberately triggers the failure the fix addresses: a region whose padding
runs off the bottom AND the right edge of the page. Before the fix, fetch_crop
left spec["region"] at the unclamped padded values while local_crop silently
cropped to the page, so the ledger recorded pixels no reader saw.

Asserts three things:
  1. the region left on the spec matches the crop actually written, and
  2. it lies wholly inside the image, and
  3. an interior region (no clamping needed) is left untouched, so the fix
     cannot have introduced a quiet shrink everywhere else.
"""
import os
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import reading_engine as eng  # noqa: E402

tmp = tempfile.mkdtemp(prefix="clamp_bt_")
page = os.path.join(tmp, "page.jpg")
Image.new("RGB", (400, 300), "white").save(page)

results = []


def check(name, cond):
    results.append((name, bool(cond)))


# --- 1. a band at the very foot of the page: padding must run off the bottom
spec = {"image": page, "region": [40, 250, 300, 40], "scale": 2}
dest = os.path.join(tmp, "corner.jpg")
eng.fetch_crop(spec, dest)
x, y, w, h = spec["region"]
gw, gh = Image.open(dest).size

check("padding was applied at all (region grew)", (w, h) != (300, 40))
check("recorded region matches the delivered crop",
      (w * 2, h * 2) == (gw, gh))
check("recorded region lies inside the page",
      x >= 0 and y >= 0 and x + w <= 400 and y + h <= 300)
print("   foot-of-page: recorded=%r delivered=%dx%d at 2x" % (spec["region"], gw, gh))

# --- 2. an interior band: nothing should be clamped away
spec2 = {"image": page, "region": [150, 120, 60, 40], "scale": 1}
dest2 = os.path.join(tmp, "mid.jpg")
eng.fetch_crop(spec2, dest2)
x2, y2, w2, h2 = spec2["region"]
gw2, gh2 = Image.open(dest2).size
pad = max(eng.PAD_MIN, round(min(60, 40) * eng.PAD_FRACTION))
check("interior region padded by exactly the default on every side",
      [x2, y2, w2, h2] == [150 - pad, 120 - pad, 60 + 2 * pad, 40 + 2 * pad])
check("interior recorded region matches delivered crop", (w2, h2) == (gw2, gh2))
print("   interior:     recorded=%r delivered=%dx%d at 1x" % (spec2["region"], gw2, gh2))

# --- 3. prove the OLD behaviour would have failed test 1
unclamped = eng.pad_region([40, 250, 300, 40])
check("the unfixed path really did overstate (this is the bug being fixed)",
      unclamped[1] + unclamped[3] > 300)
print("   unclamped padded region would have been %r on a 300px-tall page"
      % (unclamped,))

for name, ok in results:
    print(("PASS" if ok else "FAIL"), "|", name)
bad = [n for n, ok in results if not ok]
print("CLAMP BREAK-TEST PASS" if not bad else "CLAMP BREAK-TEST: %d FAILURE(S)" % len(bad))
sys.exit(1 if bad else 0)
