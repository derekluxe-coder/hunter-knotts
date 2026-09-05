#!/bin/bash
IMG="snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg"
python tools/reading_engine.py ask --id c046-body-00296 \
  --image "$IMG" --region 120,880,1580,240 --scale 3 \
  --question "This is a magnified band from an 1855 Missouri pension affidavit page (English cursive). The band should open the witnesses' affidavit, a line of the shape 'We Berry ... and M... H. ... residents of ... County ... declare ...'. Transcribe the opening TWO lines letter by letter where any NAME occurs. Then answer exactly: (1) the first witness's name as written; (2) the second witness's GIVEN name as written, letter by letter, with a stroke description of its first letter and of the letter between the initial and the surname initial (r/th); (3) the surname(s) as written. Do not normalize spellings. If the band does not open with a witness line, transcribe what is there and say so." \
  --control "name=missouri;image=$IMG;region=120,220,1580,130;expect=Missouri" \
  --control "name=november;image=$IMG;region=120,340,1580,150;expect=November" \
  --reader claude-opus \
  --new-evidence "3 Sep read was page-level (full 2600px page) with German-Kurrent controls; this ask is a tight native-resolution band on the affidavit opening with same-page same-style English controls, and three derivative documents (court copy 00297, bounty affidavit 00301, Bureau letter 00304) now render the name differently, making the letter-level question live (rule 26c)."
echo "=== T1 done, running T2 ==="
python tools/reading_engine.py ask --id c046-sig-00296 \
  --image "$IMG" --region 120,1850,1580,210 --scale 3 \
  --question "This is a magnified band from an 1855 Missouri pension affidavit page (English cursive), expected to contain the two witnesses' SIGNATURES (possibly beside or below a line of affidavit text). Transcribe every name-like stroke group letter by letter. For each, state the given name's first letter and the letters between initial and surname with stroke descriptions. If the band shows only body text with no signatures, say 'no signatures in band' and transcribe the first full line instead. Do not normalize spellings." \
  --control "name=missouri;image=$IMG;region=120,220,1580,130;expect=Missouri" \
  --control "name=november;image=$IMG;region=120,340,1580,150;expect=November" \
  --reader claude-opus \
  --new-evidence "first read of the signature zone specifically, at 3x on a native-resolution band with same-page English controls; the 3 Sep page-level read could not resolve signature-level detail."
