#!/bin/bash
python tools/reading_engine.py ask --id walker-994042-0570-head \
  --image "scratch/ky994042_0570.jpg" --region 0,150,1712,600 --scale 2 \
  --question "This band is from a Kentucky death-register page (1852-1910 county returns; printed form, handwritten fills). Read any heading or column titles visible: WHICH COUNTY and WHICH YEAR does this page state? If entry rows are visible, read the first two Name-column entries. Mark unclear strokes [?]. Do not guess a county or year the ink does not support." \
  --control "name=nic;image=snap/main/media/216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg;region=1748,645,1236,220;expect=Nicolao" \
  --control "name=geo;image=scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__20260903_205425/c2.jpg;expect=Georgi" \
  --reader claude-opus \
  --new-evidence "image 590's top band proved dark/blank; 570 is the page whose header the screen OCR saw as DEATH; control expectation now the reader-consistent word of the registered line."
