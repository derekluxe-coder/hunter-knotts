"""Place the RT0033 capture into both deploy trees as media 382 + thumb.

Media live in the deploy trees (254 files each) and ship to Netlify; the
workspace media/ folder is empty because bootstrap.py fills it on demand. So a
new document is added HERE, in both trees, byte-identical, with a mediacat
thumbnail at the same 400px long-side as every other.

FILENAME CARRIES NO PERSON NAME, deliberately. Checkpoint commits put changed
paths into commit subjects, and commit subjects are injected into every
non-Explore subagent -- the contamination channel. Record type, county,
township and the certificate's own register number are enough to find it, and
none of them is an answer to any question a blind reader will be asked.
"""
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "scratch" / "rt33_cap_a.jpg"
NAME = "382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
THUMB = "382_t.jpg"

im = Image.open(SRC)
print(f"source: {SRC.name} {im.size} {SRC.stat().st_size} bytes")

for tree in ("main", "share"):
    md = ROOT / "deploy" / tree / "media"
    mc = ROOT / "deploy" / tree / "mediacat"
    md.mkdir(parents=True, exist_ok=True)
    mc.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC, md / NAME)
    t = im.copy()
    t.thumbnail((400, 400), Image.LANCZOS)
    t.convert("RGB").save(mc / THUMB, quality=88)
    print(f"  {tree}: media/{NAME} + mediacat/{THUMB} {t.size}")

# byte-identity between the trees is a publish gate; prove it here rather than
# discover it 12 minutes into the gate sweep.
import hashlib
h = [hashlib.sha256((ROOT / "deploy" / t / "media" / NAME).read_bytes()).hexdigest()
     for t in ("main", "share")]
print("\nmedia byte-identical across trees:", h[0] == h[1])
print("sha256:", h[0][:32])
