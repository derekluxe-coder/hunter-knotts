"""Fixture for the crop-padding fix (7 Sep 2026). Proves: a region is grown on all four
sides, the padded region is what lands on the ledger, --pad 0 still gives an exact cut,
and a region at the image edge is clamped instead of running off it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import reading_engine as E
from PIL import Image

fails = []
def check(label, got, want):
    ok = got == want
    print(("  PASS  " if ok else "  FAIL  ") + label + f"   got={got} want={want}")
    if not ok: fails.append(label)

# 1. arithmetic: short side 45 -> pad = max(14, round(45*0.35)=16) = 16
check("pad_region small cell", E.pad_region([100, 100, 60, 45]), [84, 84, 92, 77])
# 2. a big region: short side 400 -> pad = 140
check("pad_region large region", E.pad_region([1000, 1000, 900, 400]), [860, 860, 1180, 680])
# 3. floor: short side 10 -> pad = max(14, 4) = 14
check("pad_region minimum floor", E.pad_region([50, 50, 20, 10]), [36, 36, 48, 38])
# 4. clamped at the origin: x=5 can only give back 5
check("pad_region clamps at 0", E.pad_region([5, 5, 60, 45]), [0, 0, 81, 66])

img = os.path.join(os.path.dirname(__file__), "..", "n4", "n1950_monroe_ed4884_s32.jpg")
W, H = Image.open(img).size
print(f"  test image {os.path.basename(img)} {W}x{H}")

# 5. fetch_crop pads by default and rewrites the spec in place (so _spec records what was read)
spec = {"image": img, "region": [1000, 2000, 600, 90], "scale": 1}
out = os.path.join(os.path.dirname(__file__), "_pad_on.jpg")
E.fetch_crop(spec, out)
w, h = Image.open(out).size
check("default pad grows the crop", (w, h), (600 + 62, 90 + 62))   # pad = max(14, round(90*.35)=32)... 
check("spec region rewritten to padded", spec["region"], [969, 1969, 662, 152])
check("spec flagged padded", spec.get("padded"), True)
check("_spec carries padded onto the ledger", E._spec(spec)["padded"], True)

# 6. --pad 0 is still an exact cut
spec0 = {"image": img, "region": [1000, 2000, 600, 90], "scale": 1, "pad": 0}
out0 = os.path.join(os.path.dirname(__file__), "_pad_off.jpg")
E.fetch_crop(spec0, out0)
check("pad=0 cuts exactly", Image.open(out0).size, (600, 90))
check("pad=0 not flagged padded", spec0.get("padded"), False)

# 7. an explicit pad value
spec5 = {"image": img, "region": [1000, 2000, 600, 90], "scale": 1, "pad": 50}
out5 = os.path.join(os.path.dirname(__file__), "_pad_50.jpg")
E.fetch_crop(spec5, out5)
check("explicit pad=50", Image.open(out5).size, (700, 190))

# 8. a region hard against the bottom-right corner is clamped, not run off the edge
spec_edge = {"image": img, "region": [W - 40, H - 30, 40, 30], "scale": 1}
oute = os.path.join(os.path.dirname(__file__), "_pad_edge.jpg")
E.fetch_crop(spec_edge, oute)
we, he = Image.open(oute).size
check("edge crop stays inside the image", (we <= 40 + 14 and he <= 30 + 14 and we > 40 and he > 30), True)

for f in (out, out0, out5, oute):
    try: os.remove(f)
    except OSError: pass
print("\nRESULT: " + ("ALL PASS" if not fails else f"{len(fails)} FAILED: {fails}"))
sys.exit(1 if fails else 0)
