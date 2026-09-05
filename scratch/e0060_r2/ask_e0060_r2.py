# -*- coding: utf-8 -*-
"""Round 2 for the E0060 mother's names (rule 26c: a re-ask needs new evidence).
New evidence: word-level crops at 6x (round 1 was the whole entry at 3x) and SAME-HAND
exemplars from the same entry used as controls, pre-scaled 6x because the engine builds
local-image controls at native size. Round 1 (target e0060-mother-name): fable and opus both
passed controls, agreed on the surname body, DISAGREED on the given name. One target id per
question. Boxes (native px, media/216, 3015x2748):
  control 'Anna'    line 1  (2395,1068)-(2530,1108)   the child's given name
  control 'Kaspari' line 2  (1990,1128)-(2185,1174)   the father's given name
  target  given     line 2  (2474,1104)-(2620,1156)   the word between 'et' and 'nata'
  target  surname   line 3  (2022,1162)-(2190,1208)   the first word of line 3
Standing controls: Georgi / B (Transkribus IIIF JXKQ..., as in every run since 3 Sep)."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
IMG = os.path.join(WS, "deploy", "main", "media",
                   "216_Mechenried_baptisms_folio97_AnnaDorothea_Bruenner_1777.jpg")
R2 = os.path.join(WS, "scratch", "e0060_r2")
CTL_G = "name=g;base=JXKQUDSXOQEVCLJFWWVORHPL;region=1989,2197,191,69;expect=Georgi"
CTL_B = "name=b;base=JXKQUDSXOQEVCLJFWWVORHPL;region=882,1205,162,67;expect=B"
CTL_ANNA = "name=a;image=" + os.path.join(R2, "ctl_anna_L1_x6.jpg") + ";expect=Anna"
CTL_KASP = "name=k;image=" + os.path.join(R2, "ctl_kaspari_L2_x6.jpg") + ";expect=Kaspari"
SCRIPT = ("an 18th-century Latin Catholic baptism register from Lower Franconia "
          "(Latin formulae; personal names written in a German Kurrent-influenced hand)")
Q_GIVEN = ("This crop holds ONE word: the mother's given name in a Latin baptism entry. It stands "
           "between 'et' on its left and 'nata' on its right; fragments of those neighbours may be visible "
           "at the edges and are not part of the word. First count the letters. Then describe every stroke "
           "in order, stating for each letter whether it has an ascender, a descender below the baseline, "
           "or neither. Only after that, give the word letter by letter, marking every letter that will "
           "not resolve.")
Q_SURN = ("This crop holds ONE word: the mother's maiden surname at the start of a line, written with the "
          "German feminine ending. First describe the strokes of the initial capital and say which capitals "
          "they fit. Then give the whole word letter by letter, marking every letter that will not resolve.")
RUNS = [
  ("e0060-mother-given",   "2474,1104,146,52", Q_GIVEN, [CTL_G, CTL_ANNA, CTL_KASP]),
  ("e0060-mother-surname", "2022,1162,168,46", Q_SURN,  [CTL_G, CTL_B, CTL_KASP]),
]
for tid, region, q, ctls in RUNS:
    for reader in ("cowork-fable", "cowork-opus"):
        cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask",
               "--id", tid, "--image", IMG, "--region", region, "--scale", "6",
               "--question", q, "--script", SCRIPT, "--reader", reader]
        for c in ctls:
            cmd += ["--control", c]
        r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=600)
        print(f"=== {tid} / {reader} rc={r.returncode}")
        print(r.stdout)
        if r.stderr.strip():
            print("--stderr--"); print(r.stderr)
