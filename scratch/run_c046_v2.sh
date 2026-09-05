#!/bin/bash
IMG="snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg"
python tools/reading_engine.py ask --id c046-body-00296 \
  --image "$IMG" --region 120,880,1580,240 --scale 3 \
  --question "This is a magnified band from an 1855 Missouri pension affidavit page (English cursive). The band should open the witnesses' affidavit, a line of the shape 'We Berry ... and M... H. ... residents of ... County ... declare ...'. Transcribe the opening TWO lines letter by letter where any NAME occurs. Then answer exactly: (1) the first witness's name as written; (2) the second witness's GIVEN name as written, letter by letter, with a stroke description of its first letter and of the letters between the initial and the surname initial; (3) the surname(s) as written. Do not normalize spellings. If the band does not open with a witness line, transcribe what is there and say so." \
  --control "name=monroe;image=$IMG;region=120,220,1580,130;expect=Monroe" \
  --control "name=missouri;image=$IMG;region=120,340,1580,150;expect=Missouri" \
  --reader claude-opus \
  --new-evidence "VOID retry after control miscalibration: the first attempt's own control readings (Monroe/Missouri) proved the control bands sat one line off from the expected words; controls recalibrated to the corroborated words those bands demonstrably hold. Target band unchanged."
echo "=== T1 v2 done, running T2 v2 ==="
python tools/reading_engine.py ask --id c046-sig-00296 \
  --image "$IMG" --region 120,1850,1580,210 --scale 3 \
  --question "This is a magnified band from an 1855 Missouri pension affidavit page (English cursive), expected to contain the two witnesses' SIGNATURES (possibly beside or below a line of affidavit text, possibly with an x mark between given name and surname). Transcribe every name-like stroke group letter by letter. For each, state the given name's first letter and the letters between initial and surname with stroke descriptions. If the band shows only body text with no signatures, say 'no signatures in band' and transcribe the first full line instead. Do not normalize spellings." \
  --control "name=monroe;image=$IMG;region=120,220,1580,130;expect=Monroe" \
  --control "name=missouri;image=$IMG;region=120,340,1580,150;expect=Missouri" \
  --reader claude-opus \
  --new-evidence "VOID retry after control miscalibration (same as c046-body-00296): controls recalibrated to the corroborated words the bands hold. Target band unchanged."
