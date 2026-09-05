# -*- coding: utf-8 -*-
"""5 Sep 2026: the publish gate's broken-image check reads every 'media/NNN' token on the rendered page up to the next
space, so a caption phrase like '(header read on media/327)' renders as a reference to a file 'media/327)'. In the six
captions written tonight, cross-references to other files are re-worded as 'image NNN'. Captions only; no reading changes."""
import json, os, re
p = os.path.join(r"C:\Users\derek\hunter-knotts", "record", "sources.json")
src = json.load(open(p, encoding="utf-8"))
n = 0
for s in src:
    if re.match(r"media/32[2-7]_", s["id"]):
        new = re.sub(r"\bmedia/(\d{3})\b", r"image \1", s["caption"])
        if new != s["caption"]:
            s["caption"] = new; n += 1
json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("captions re-worded:", n)
