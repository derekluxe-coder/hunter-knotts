"""Check every new reading's recorded region against the crop actually delivered.

The engine pads each region by 35% of its short side and records the PADDED
region. Where padding runs off the edge of the image the crop is clamped but
the recorded region is not, so a box_fractional can claim to extend past the
page. Verify the artifact, not the request: compare the delivered t1.jpg's
pixel dimensions against region*scale and report any mismatch.
"""
import json
import os

from PIL import Image

RUNS = json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))
NEW = {"in1922-cert35934-parents", "in1917-cert104-physician",
       "in1917-cert104-burial", "in1917-cert104-parent-birthplaces",
       "kn1900-line70-relation", "kn1900-line70-birth"}

seen = set()
for r in RUNS:
    tid = r.get("target_id")
    if tid not in NEW or tid in seen:
        continue
    seen.add(tid)
    spec = r["target_spec"]
    x, y, w, h = spec["region"]
    scale = spec["scale"]
    path = os.path.join("scratch", "vision_test", "engine", r["run_id"], "t1.jpg")
    got_w, got_h = Image.open(path).size
    want_w, want_h = w * scale, h * scale
    flag = "OK " if (got_w, got_h) == (want_w, want_h) else "CLAMPED"
    print("%-8s %-36s recorded=%s x%d -> want %dx%d, delivered %dx%d"
          % (flag, tid, [x, y, w, h], scale, want_w, want_h, got_w, got_h))
    if flag == "CLAMPED":
        print("         actual region read = [%d, %d, %d, %d]"
              % (x, y, got_w // scale, got_h // scale))
