# -*- coding: utf-8 -*-
"""publish.py's link check reads every 'media/...' token in the rendered front page up to the next
whitespace, so a caption's '(media/370).' becomes a broken reference. Refer to images by number in prose."""
import json, os, re
REC = r"C:\Users\derek\hunter-knotts\record"
src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
n = 0
for s in src:
    if s["id"].startswith(("media/365_", "media/366_", "media/367_", "media/368_", "media/369_", "media/370_", "media/371_")):
        for k in ("caption", "transcription", "citation"):
            v = s.get(k) or ""
            new = re.sub(r"\(media/(\d{3})([^)]*)\)", r"(image \1\2)", v)
            new = re.sub(r"(?<![\w/])media/(\d{3})(?![\w_])", r"image \1", new)
            if new != v:
                s[k] = new; n += 1
json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("captions rewritten:", n)
negs = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
m = 0
for g in negs:
    if g.get("negative_id") in ("N044", "N045"):
        for k in ("searched_for", "where", "result", "what_was_found", "what_this_bounds"):
            v = g.get(k) or ""
            new = re.sub(r"\(media/(\d{3})([^)]*)\)", r"(image \1\2)", v)
            new = re.sub(r"(?<![\w/])media/(\d{3})(?![\w_])", r"image \1", new)
            if new != v:
                g[k] = new; m += 1
        g["reopen_when"] = [re.sub(r"\(media/(\d{3})([^)]*)\)", r"(image \1\2)", x) for x in g["reopen_when"]]
json.dump(negs, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
open(os.path.join(REC, "negatives.json"), "a", encoding="utf-8", newline="\n").write("\n")
print("negative fields rewritten:", m)
