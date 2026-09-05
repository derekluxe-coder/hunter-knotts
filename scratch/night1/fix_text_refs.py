# -*- coding: utf-8 -*-
"""5 Sep 2026: same fix as fix_caption_refs.py for the prose fields written tonight (events E0114, E0255-E0266;
persons 46/47/92/93 notes; conflict C052; negative N040): 'media/NNN' cross-references inside prose become
'image NNN' so the rendered page's broken-image check does not read the trailing punctuation as a filename.
source_ids / evidence lists are untouched."""
import json, os, re
REC = os.path.join(r"C:\Users\derek\hunter-knotts", "record")
pat = re.compile(r"\bmedia/(\d{3})\b(?![_\w])")
def fix(o, keys):
    n = 0
    for k in keys:
        if isinstance(o.get(k), str):
            new = pat.sub(r"image \1", o[k])
            if new != o[k]: o[k] = new; n += 1
    return n
n = 0
p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
ids = {f"E{i:04d}" for i in range(255, 267)} | {"E0114"}
for e in ev:
    if e["event_id"] in ids: n += fix(e, ("basis", "note", "read_by", "single_source_reason", "place"))
json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
for x in ps:
    if x.get("ahn") in ([46], [47], [92], [93]):
        x["notes"] = [pat.sub(r"image \1", t) for t in x["notes"]]; n += 1
json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
for c in cf:
    if c["conflict_id"] == "C052":
        n += fix(c, ("note", "resolves_if", "question"))
        for pos in c["positions"]: n += fix(pos, ("support",))
json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
p = os.path.join(REC, "negatives.json"); ng = json.load(open(p, encoding="utf-8"))
for x in ng:
    if x.get("negative_id") == "N040": n += fix(x, ("where", "result", "next", "note"))
json.dump(ng, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
for s in src:
    if re.match(r"media/32[2-7]_", s["id"]): n += fix(s, ("verified_against_image", "transcription", "caption"))
json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("fields re-worded:", n)
