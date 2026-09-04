#!/bin/bash
python tools/reading_engine.py ask --id walker-994042-0590-head \
  --image "scratch/ky994042_0590.jpg" --region 0,0,1712,450 --scale 2 \
  --question "This is the top band of a Kentucky death-register page (1852-1910 county returns, printed form with handwritten fills). Read the heading: WHICH COUNTY and WHICH YEAR does this page state? Also read the first 2-3 entry rows' Name column if visible. Mark unclear strokes [?]. Do not guess a county or year the ink does not support." \
  --control "name=nic;image=snap/main/media/216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg;region=1748,645,1236,220;expect=Bruenner" \
  --control "name=geo;image=scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__20260903_205425/c2.jpg;expect=Georgi" \
  --reader claude-opus \
  --new-evidence "VOID retry at opus with the control expectation anchored on the registered reading's own middle word (the sonnet run's control read 'Nicolaus' from the same box — the box is the Nicolaus/Bruenner line per registered reading E0200)."
