# -*- coding: utf-8 -*-
"""5 Sep 2026, evening: one wording correction. The record called FamilySearch's 'Indiana, Death Index, 1882-1920' entries
'WPA cards'. What is verifiable (FamilySearch's collection page and wiki; Ancestry's original-data note quoted by Evidence
Explained): the index was compiled by the Indiana Works Progress Administration c. 1938-1941 from county and city health
office death records. Whether it was kept on cards or in books is not stated anywhere the session could read, so the
word 'card' is withdrawn. Record edits ONLY in record/."""
import json, os
WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")

def sub(obj, key, old, new):
    v = obj.get(key) or ""
    if old not in v:
        raise SystemExit(f"fix2: {obj.get('id') or obj.get('event_id') or obj.get('conflict_id')} {key}: {old[:70]!r} not found")
    obj[key] = v.replace(old, new)

def main():
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    s = next(x for x in src if x["id"] == "familysearch:ark:/61903/1:1:VZ7V-MCJ")
    sub(s, "repository", "Indiana WPA index cards; City Health Office, New Albany, book CH-15 p. 90",
        "the Indiana Works Progress Administration's index, compiled c. 1938-1941, of the City Health Office, New Albany, death register, book CH-15 p. 90")
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: VZ7V-MCJ repository reworded")

    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    e = next(x for x in ev if x["type"] == "death" and x.get("person_ahn") == 44 and str(x["date"]).startswith("1910"))
    sub(e, "basis", "FamilySearch's Indiana Death Index (the city health office's WPA card) has 4 Oct 1910",
        "FamilySearch's Indiana Death Index, 1882-1920 (the WPA's index of the city health office's register) has 4 Oct 1910")
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events:", e["event_id"], "basis reworded")

    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    c = next(x for x in cf if x.get("subject_ahn") == 44 and "4 or 5 October 1910" in x.get("question", ""))
    pos = c["positions"][1]
    sub(pos, "support", "FamilySearch's Indiana Death Index, 1882-1920 (the city health office's WPA card): William H. Stephens, died 4 October 1910, New Albany.",
        "FamilySearch's Indiana Death Index, 1882-1920 (the WPA's index of the city health office's register, compiled c. 1938-1941): William H. Stephens, died 4 October 1910, New Albany.")
    sub(c, "note", "as does the city register's card.", "as does the WPA index of the city register.")
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts: C056 reworded")

if __name__ == "__main__":
    main()
