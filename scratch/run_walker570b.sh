#!/bin/bash
python tools/reading_engine.py ask --id walker-994042-0570-county-year \
  --image "scratch/ky994042_0570.jpg" --region 0,0,4072,900 --scale 1 \
  --question "This is the top third of a Kentucky death-register page (1852-1910 county returns; printed DEATHS form with handwritten fills). Above the column titles there is usually a handwritten or printed line naming the MONTH, the COUNTY, and the YEAR. Read that line: which county, which month/year? Also read the first two rows of the Name of Deceased column. Mark unclear strokes [?]. Do not guess a county or year the ink does not support." \
  --control "name=geo;image=scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__20260903_205425/c2.jpg;expect=Georgi" \
  --reader claude-opus \
  --new-evidence "the E0200-derived control crop proved unstable (three different words in three runs — multi-line box at preview scale); dropped for the proven Georgi control. Wider band at native resolution."
