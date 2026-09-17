"""Apply the 17 Sep housekeeping fixes to scratch/prep_de/certify_steps.json.

Three defects, all found by measurement, none of them spending a credit:

  step 5  its frame path pointed at scratch/matricula/03161_03_0018.jpg, which
          DOES NOT EXIST. The frame is scratch/calibration/03161_03_0018.jpg
          (3096x2748). The existing region [1500,800,1400,1900] fits that file
          (x->2900, y->2700), so only the path moves.

  step 3  region [1200,400,1800,1200] on a frame 1737 px wide: the band ran to
          x3000, i.e. 1263 px PAST the right edge.
  step 4  region [300,300,2400,2000] on a frame 1772 px wide: ran to x2700,
          928 px past the edge.

          Both regions were written for a FULL two-page frame and then pointed
          at a HALF-PAGE crop. A region that overruns does not fail loudly - it
          silently renders a narrower crop than the run sheet claims. Same
          class as 22.13(2) and 22.14(8). New bands are aimed at the written
          block, verified by render AND by eye (scratch/_reaim/*_check.png).

Nothing here stamps a control or spends a reader.
"""
import json
import shutil
import sys
from pathlib import Path

P = Path("scratch/prep_de/certify_steps.json")
d = json.loads(P.read_text(encoding="utf-8"))

# ---------------------------------------------------------------- step 5
s5 = d["5"]
old5 = s5["frame"]
s5["frame"] = "scratch/calibration/03161_03_0018.jpg"
s5["frame_note"] = (
    "17 Sep: repointed from scratch/matricula/03161_03_0018.jpg, which does not "
    "exist on disk, to scratch/calibration/03161_03_0018.jpg (3096x2748), which "
    "does. The region [1500,800,1400,1900] was NOT changed: it fits this file "
    "(x1500-2900 of 3096, y800-2700 of 2748), verified by size check. The two "
    "extra_frames (03168_01_0013 at 3362x2717 and 03168_01_0017 at 3433x2717) "
    "were checked in the same pass and their regions fit; they are present in "
    "both scratch/matricula/ and scratch/calibration/ and were left alone.")

# ---------------------------------------------------------------- step 3
s3 = d["3"]
old3 = list(s3["region"])
s3["region"] = [200, 150, 1310, 1200]
s3["pad"] = 0
s3["region_note"] = (
    "17 Sep, RE-AIMED BEFORE ANY READER WAS SPENT. The old region "
    "[1200,400,1800,1200] was written for a full two-page frame and pointed at "
    "a HALF-PAGE crop: 03168_03_0009R is 1737 px wide, so the band ran to "
    "x3000 - 1263 px past the right edge - and would have rendered a silently "
    "truncated crop while the run sheet claimed 1800 px of width. It also "
    "started at x1200, which on this file is PAST the last entry, so the crop "
    "would have held almost no writing at all. New band x200-1510, y150-1350 "
    "(native 1310x1200, 3930x3600 at scale 3) verified by render and by eye "
    "(scratch/_reaim/step3_check.png): it holds the table rules at the top, the "
    "'Nro 17' header, the page number, and ALL SIX couple entries in BOTH "
    "columns, whole, with nothing clipped on any side. Aimed from ink geometry "
    "(scratch/_reaim_s3_s4.py), not by reading the page.")
s3["residual_note"] = (
    "Clean band - unlike steps 1 and 2 this page's lines do not interleave, so "
    "no neighbouring entry is clipped in. The lower ~55% of the page is blank "
    "ruled table and is deliberately excluded.")

# ---------------------------------------------------------------- step 4
s4 = d["4"]
old4 = list(s4["region"])
s4["region"] = [107, 140, 1660, 2010]
s4["pad"] = 0
s4["region_note"] = (
    "17 Sep, RE-AIMED BEFORE ANY READER WAS SPENT. The old region "
    "[300,300,2400,2000] ran to x2700 on a frame 1772 px wide - 928 px past "
    "the right edge - for the same reason as step 3 (full-frame coordinates on "
    "a half-page crop). New band x107-1767, y140-2150 (native 1660x2010, "
    "3320x4020 at scale 2) verified by render and by eye "
    "(scratch/_reaim/step4_check.png): page number 118, the full two-row column "
    "header, and all three household blocks with their Eltern lines, the "
    "Copulation date column, and the Hausmutter column.")
s4["residual_note"] = (
    "TRUNCATION THAT IS NOT THE BAND'S FAULT, stated so no one re-aims it "
    "again: the HALF-PAGE CROP ITSELF cuts the table's right-hand 'Alter' "
    "sub-columns at the frame edge (x1772). The band already reaches that edge, "
    "so those digits cannot be recovered by re-aiming - only by re-fetching the "
    "full two-page frame. Question 1 asks for 'every date beside' the head, and "
    "part of that column is simply not on this file. Readers must be allowed to "
    "report it as cut off rather than invent it.")

P.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
print("step 5 frame :", old5, "->", s5["frame"])
print("step 3 region:", old3, "->", s3["region"])
print("step 4 region:", old4, "->", s4["region"])
print("written", P)
sys.exit(0)
