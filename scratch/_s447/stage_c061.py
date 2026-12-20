"""Stage blind two-family reads of the 1870 and 1910 census pages captured 2 Oct 2026
(FamilySearch images 3:1:S3HY-69RB-VZ and 3:1:33SQ-GRNX-3R9). Open-form questions;
they name no person, date or place. Controls are same-page, same-hand words outside
the target rows and are not answers to any target cell."""
import json, subprocess, sys
sys.path.insert(0, "scratch/_s447")
exec(open(r"C:\Users\derek\AppData\Local\Temp\hk_recheck_60pbsahg\stage_q.py", encoding="utf-8").read())
I70 = "scratch/_s447/fs1870_S3HY-69RB-VZ.jpg"
I10 = "scratch/_s447/fs1910_33SQ-GRNX-3R9.jpg"
Q70 = FORM + ("Its columns, left to right, are: printed line number; dwelling-houses numbered in order of visitation; "
  "families numbered in order of visitation; name of every person; age at last birthday; sex; color; profession, "
  "occupation or trade; value of real estate owned; value of personal estate; place of birth; father of foreign birth; "
  "mother of foreign birth. The last two columns hold only an affirmative mark: write it as '/'." + ROWS + RULES)
Q10A = FORM + ("Its columns, left to right, are: printed line number; house number; number of dwelling house in order of "
  "visitation; number of family in order of visitation; name of each person; relationship to the head of the family; "
  "sex; color or race; age at last birthday; whether single, married, widowed or divorced; number of years of present "
  "marriage; mother of how many children; number of these children living." + ROWS + RULES)
Q10B = FORM + ("Its columns, left to right, are: place of birth of this person; place of birth of the father of this "
  "person; place of birth of the mother of this person. A cell may also carry a language written after or above the "
  "place; give it as written." + ROWS + " The image holds the right-hand part of the same rows as its left-hand "
  "neighbour, so give the rows strictly in top-to-bottom order and number them 1, 2, 3 ... yourself." + RULES)
C70 = [("p", I70, (1885, 2078, 380, 72), "Pennsylvania"), ("e", I70, (655, 2132, 295, 78), "Elizabeth")]
C10 = [("n", I10, (2118, 845, 310, 55), "Nebraska"), ("m", I10, (2485, 2210, 345, 60), "Maryland")]
T = [
 ("c061-1870-p59-rows", I70, (60, 1100, 2360, 825), Q70, S_19, C70),
 ("c061-1870-p59-header", I70, (150, 60, 3050, 330), Q["HDR"], S_19, C70),
 ("c061-1910-s6a-rows-left", I10, (230, 3040, 1900, 615), Q10A, S_20, C10),
 ("c061-1910-s6a-rows-right", I10, (2120, 3040, 1100, 615), Q10B, S_20, C10),
 ("c061-1910-s6a-header-left", I10, (150, 40, 2950, 330), Q["HDR"], S_20, C10),
 ("c061-1910-s6a-header-right", I10, (3050, 40, 2900, 330), Q["HDR"], S_20, C10),
]
staged = []
for tid, img, (x, y, w, h), q, script, ctrls in T:
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [sys.executable, "-B", "tools/reading_engine.py", "ask", "--id", tid, "--image", img,
               "--region", "%d,%d,%d,%d" % (x, y, w, h), "--scale", "1", "--pad", "6",
               "--question", q, "--script", script, "--reader", reader]
        for nm, ci, (cx, cy, cw, ch), ex in ctrls:
            cmd += ["--control", "name=%s;image=%s;region=%d,%d,%d,%d;expect=%s;scale=1;pad=3" % (nm, ci, cx, cy, cw, ch, ex)]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        line = next((l for l in p.stdout.splitlines() if l.startswith("PENDING")), None)
        rid = line.split()[1] if line else None
        print(tid, reader, "->", rid or ("FAILED rc=%d %s" % (p.returncode, (p.stdout + p.stderr)[-400:])))
        staged.append({"target": tid, "reader": reader, "run_id": rid})
json.dump(staged, open("scratch/_s447/staged_c061.json", "w"), indent=1)
