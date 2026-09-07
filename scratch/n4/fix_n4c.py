# -*- coding: utf-8 -*-
"""The withdrawn reading survived in one more place - the certificate's own full
transcription, which presented 'Elmer L. Kilgore' as the document's text. This is the
5 Sep lesson (scan the whole record for a withdrawn string, do not stop at the event)."""
import json, os
WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M360 = "media/360_1908_birth_certificate_Frederick_Earle_Kilgore_Alexandria_Madison_IN.jpg"
src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
n = 0
for s in src:
    if s.get("id") == M360:
        for f in ("transcription", "caption"):
            before = s.get(f, "")
            s[f] = before.replace("FATHER Full Name Elmer L. Kilgore",
                                  "FATHER Full Name El[m/n]er L. Kilgore")
            s[f] = s[f].replace("FATHER 'Elmer L. Kilgore' (the given name is DISPUTED",
                                "FATHER 'El[m/n]er L. Kilgore' (the given name is DISPUTED")
            if s[f] != before:
                n += 1
                print("fixed", f)
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("fields corrected:", n)
