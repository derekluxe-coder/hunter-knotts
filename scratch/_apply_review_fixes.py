"""Second pass on the 17 Sep housekeeping, after an adversarial review of the
first pass confirmed three defects. All three were mine.

  step 4  I wrote "cannot be recovered by re-aiming - only by re-fetching the
          full two-page frame". THE FULL FRAME WAS ALREADY ON DISK:
          scratch/matricula/03168_03_0019.jpg, 3545x2962 = 1772 (the L half) +
          1773, same height, and the L half is pixel-equivalent to its left
          portion (mean abs diff 0.158/255, max 8 = JPEG noise). What the
          x=1772 cut removes is the ENTIRE "Verhaeltnisse der Kinder" block -
          the children's names, birth dates, deaths and their own Copulation
          columns - which is exactly the evidence step 4's `feeds` key points
          at. A note telling the next session the data is unrecoverable, when
          it is one already-downloaded file away, is worse than no note.

  step 5  I "verified" the repoint with a fits-inside-the-frame arithmetic
          check. That is a check that cannot fail on AIM, and the aim was
          wrong: on the real image the band began 440px BELOW the register's
          column header, excluded the first data rows, split the right border
          rule and ran its last 80px into the black scan surround. Steps 3 and
          4 were re-aimed by render AND eye the same afternoon; step 5 was not,
          purely because its arithmetic happened to pass.

  manifest  the new control's entry claimed frame 03160_08_0029 has no
          transcript "(only 0023 and 0024 do)". False: 0025-0028 all have .txt
          and .page.xml under the alternate stem 08_00NN_foliosNN-NN. The
          CONCLUSION for 0029 stands - there is no 08_0029 anything in
          tk_results - but the stated reason would mislead the next person into
          treating 0025-0028 as transcript-free.

step 3 was re-checked against its own full frame and needs NO change: the
facing page (p.102) is blank, so 03168_03_0009R truncates nothing.
"""
import json
import sys
from pathlib import Path

from PIL import Image

# ---------------------------------------------------------------- step 4
S4_FRAME = "scratch/matricula/03168_03_0019.jpg"
S4_REGION = [150, 130, 3230, 2000]
# ---------------------------------------------------------------- step 5
S5_FRAME = "scratch/calibration/03161_03_0018.jpg"
S5_REGION = [1530, 360, 1420, 2180]

for f, r in ((S4_FRAME, S4_REGION), (S5_FRAME, S5_REGION)):
    W, H = Image.open(f).size
    x, y, w, h = r
    assert x >= 0 and y >= 0 and x + w <= W and y + h <= H, (f, r, W, H)
    print(f"{f}  {W}x{H}  band x{x}..{x+w} y{y}..{y+h}  OK")

P = Path("scratch/prep_de/certify_steps.json")
d = json.loads(P.read_text(encoding="utf-8"))

s4 = d["4"]
s4["frame"] = S4_FRAME
s4["region"] = S4_REGION
s4["pad"] = 0
s4["region_note"] = (
    "17 Sep, SECOND PASS after adversarial review. The first pass re-aimed this "
    "step onto the HALF-PAGE crop 03168_03_0019L and told the next session the "
    "table's right-hand columns were unrecoverable. That was WRONG: the full "
    "two-page frame 03168_03_0019.jpg (3545x2962 = 1772 + 1773) was already on "
    "disk at identical resolution, and the half-page cut at x1772 was severing "
    "the whole 'Verhaeltnisse der Kinder' block - the children's given names "
    "with birth dates, the Tod column, and their own Copulation 'wann? / mit "
    "wem?' columns - which is precisely what slots 332/333 and the "
    "Anna/Kunigunde question turn on. Now aimed at the FULL SPREAD: x150-3380, "
    "y130-2130, verified by render and by eye "
    "(scratch/_reaim/step4_full_seam.png shows what the old crop removed). "
    "Supersedes the earlier [107,140,1660,2010] on the L half, which itself "
    "superseded [300,300,2400,2000] (a full-frame region pointed at a half-page "
    "crop, overrunning the right edge by 928px).")
s4["residual_note"] = (
    "WITHDRAWN AND CORRECTED: the previous residual_note said the right-hand "
    "Alter sub-columns 'cannot be recovered by re-aiming - only by re-fetching "
    "the full two-page frame'. Nothing needed re-fetching; the full frame was "
    "already present and is now the step's frame. No known truncation remains. "
    "SIZE CAUTION, flagged rather than silently decided: the band is 3230x2000 "
    "native, so at scale 2 it renders 6460x4000, and NEXT_SESSION section 2 "
    "warns the CLI reader downsizes large crops. This step is a natural "
    "candidate for TWO asks - the left page (householder, wife, their Eltern) "
    "and the right page (the children's block) - rather than one very wide "
    "crop. That is a redesign of the step's questions, so it is named here for "
    "a session that owns the step, not changed in passing.")

s5 = d["5"]
old5 = list(s5["region"])
s5["region"] = S5_REGION
s5["pad"] = 0
s5["region_note"] = (
    "17 Sep, SECOND PASS after adversarial review. The first pass repointed the "
    "frame (the old path did not exist) and checked ONLY that the inherited "
    "region " + str(old5) + " fitted inside the new file. THAT IS A CHECK THAT "
    "CANNOT FAIL ON AIM, and the aim was wrong: on the real image the band "
    "started ~440px below the register's column-header row, so a reader asked "
    "for 'every trailing number' in a cell would have had NO header binding the "
    "Zeit (Tag/Monat/Jahr) columns to the Folio column; the first data rows of "
    "the H block were outside the band; the right edge split the table's double "
    "border rule; and the bottom ~80px lay in the black scan surround, off the "
    "page entirely. Re-aimed to x1530-2950, y360-2540 and VERIFIED BY RENDER "
    "AND BY EYE (scratch/_reaim/step5_check.png): the full header row "
    "(Familien-Namen | Tauf-Namen | Zeit [Tag Monat Jahr] | Folio | "
    "Bemerkungen) and every data row of the right-hand page, whole, with both "
    "column rules inside and no scan surround.")
s5["frame_note"] = s5.get("frame_note", "") + (
    " SECOND PASS 17 Sep: the repoint itself stands (the old matricula path "
    "does not exist; this file does), but the region it inherited did not, and "
    "has been re-aimed - see region_note.")

P.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
print("step 4 ->", s4["frame"], s4["region"])
print("step 5 ->", s5["frame"], s5["region"])

# --------------------------------------------------- manifest correction
corr = {
    "base_id": "03160_08_0029",
    "file": "ctrl_20260917_085000_00.jpg",
    "correction_of": "ctrl_20260917_085000_00",
    "ts": "2026-09-17T10:05:00",
    "purpose": (
        "CORRECTION to the entry above, appended rather than rewritten because "
        "this manifest is append-only. That entry justified its ink-only expect "
        "with 'Frame 03160_08_0029 has NO local transcript and NO PAGE XML in "
        "scratch/tk_results (only 0023 and 0024 do)'. THE PARENTHETICAL IS "
        "FALSE: 03160_08_0025, _0026, _0027 and _0028 ALL have .txt and "
        ".page.xml in scratch/tk_results, filed under the alternate stem "
        "08_00NN_foliosNN-NN (08_0025_folios44-45, 08_0026_folios46-47, "
        "08_0027_folios48-49, 08_0028_folios50-51), which a listing for "
        "'03160_08_*' does not match. THE CONCLUSION IS UNCHANGED AND STILL "
        "TRUE: there is no 08_0029 file of any kind in tk_results, so no "
        "machine reading of frame 03160_08_0029 exists and the 'Kürschner' "
        "expect could only have come from ink. NOTE FOR THE SAME REASON: the "
        "14 Sep step-1 card ctrl_20260914_194511_00 makes the identical "
        "mistake about 03160_08_0027 - that frame DOES have a transcript "
        "(08_0027_folios48-49), so its 'Dominico' expect was NOT protected by "
        "the absence of a machine reading and rests on the eye alone. Worth "
        "re-checking before that card is leaned on again.")
}
with open("scratch/mcp_crops/manifest.jsonl", "a", encoding="utf-8") as fh:
    fh.write(json.dumps(corr, ensure_ascii=False) + "\n")
print("manifest correction appended")
sys.exit(0)
