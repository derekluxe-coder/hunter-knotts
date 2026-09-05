#!/bin/bash
GEO="scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__20260903_205425/c2.jpg"
python tools/reading_engine.py ask --id tg-03168-idx-0007-L-sparse \
  --image "scratch/tg2/tg_0007_L_sparse.jpg" --region 0,0,3092,900 --scale 1 \
  --question "This is a magnified crop of a surname-index page from the Humprechtshausen family book (ca.1720-1885), German Kurrent script. Sparse index entries are visible (surname followed by page number(s)). For EACH entry in order, transcribe the surname letter by letter (mark unresolved letters [?]) and the page number(s) digit by digit. State explicitly whether any surname begins B-r-u (Bru..., e.g. Brunner/Bruenner). Do not force a familiar name onto ambiguous strokes." \
  --control "name=lev;image=snap/main/media/216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg;region=1748,618,1236,247;expect=Levante" \
  --control "name=geo;image=$GEO;expect=Georgi" \
  --reader claude-opus \
  --new-evidence "Second band of the same index frame after the right-half sparse band proved to be D-surnames; left-half sparse region not yet read at any resolution. Controls now anchored on the record's own registered reading (E0200) plus the tg-idx-0004 passing crop."
