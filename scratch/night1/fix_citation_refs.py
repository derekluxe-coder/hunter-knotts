# -*- coding: utf-8 -*-
"""5 Sep 2026: the 'citation' field renders on the page too; the media/327 cross-reference in the 1850 census
citation (sources 323, 324, 327) is re-worded as 'image 327'."""
import json, os, re
p = os.path.join(r"C:\Users\derek\hunter-knotts", "record", "sources.json")
src = json.load(open(p, encoding="utf-8")); n = 0
for s in src:
    if re.match(r"media/32[2-7]_", s["id"]):
        for k in ("citation", "repository"):
            if isinstance(s.get(k), str):
                new = re.sub(r"\bmedia/(\d{3})\b(?![_\w])", r"image \1", s[k])
                if new != s[k]: s[k] = new; n += 1
json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("citation/repository fields re-worded:", n)
