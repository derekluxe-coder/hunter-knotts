#!/bin/bash
ENG="scratch/vision_test/engine/audit3-folio72-bride-line__claude-opus__20260903_072831"
python tools/reading_engine.py ask --id tg-03168-idx-0007-entries \
  --image "scratch/tg2/tg_0007_R_entries5.jpg" --region 0,0,3094,1300 --scale 1 \
  --question "This is a magnified crop of the sparse-entry region of a surname-index page from the Humprechtshausen family book (ca.1720-1885), German Kurrent script. Approximately five index entries are visible, each a surname followed by page number(s). For EACH entry in order, transcribe: the surname letter by letter (mark unresolved letters [?]) and the page number(s) digit by digit. Then state explicitly whether any surname begins B-r-u (Bru...) such as Brunner/Bruenner/Bruhner/Brunn, and if so give that entry's page number exactly, digit by digit, including any superscript or following digits. Do not force a familiar name onto ambiguous strokes." \
  --control "name=g;image=$ENG/c1.jpg;expect=Georgi" \
  --control "name=b;image=$ENG/c2.jpg;expect=B" \
  --reader claude-opus \
  --new-evidence "The 3 Sep scans were page-level and the sub-readers receive downsampled previews of large images (root cause per tray reconciliation); this ask is a 5-entry crop at 2x native resolution within the size band proven readable tonight (C046)."
